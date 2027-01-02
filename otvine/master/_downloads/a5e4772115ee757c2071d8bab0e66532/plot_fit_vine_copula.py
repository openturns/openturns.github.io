"""
Estimate a Vine copula
======================
"""

# %%
import importlib.util
import io
import shutil

import matplotlib.pyplot as plt
import openturns as ot
import otvine


def show_vine(vine, title):
    """Render the vine structure with pydot, if available."""
    if importlib.util.find_spec("pydot") is None or shutil.which("dot") is None:
        print(f"pydot/graphviz not available: skipping graph of {title}")
        return
    png = vine.toPydot().create_png()
    plt.figure()
    plt.imshow(plt.imread(io.BytesIO(png)))
    plt.axis("off")
    plt.title(title)


# %%
# Generate a sample from a 4-dimensional D-vine copula
ot.RandomGenerator.SetSeed(0)
true_copula = otvine.VineCopula(["A", "B", "C", "D"])
true_copula.addEdge("A", "B", [], ot.FrankCopula(3.0))
true_copula.addEdge("B", "C", [], ot.GumbelCopula(2.0))
true_copula.addEdge("C", "D", [], ot.FrankCopula(2.0))
true_copula.addEdge("A", "C", ["B"], ot.ClaytonCopula(1.5))
true_copula.addEdge("B", "D", ["C"], ot.GumbelCopula(1.5))
true_copula.addEdge("A", "D", ["B", "C"], ot.ClaytonCopula(2.0))
sample = true_copula.getSample(1000)
# Independent validation sample from the same true copula, used
# below to compare the fitted forms out of sample
ot.RandomGenerator.SetSeed(1)
validation_sample = true_copula.getSample(1000)

# %%
# The true vine used to generate the sample
for edge in true_copula.getEdges():
    conditioning = " | " + ", ".join(edge.conditioning) if edge.conditioning else ""
    print(f"{edge.first}-{edge.second}{conditioning}: {edge.copula}")
show_vine(true_copula, "True D-vine")

# %%
# Estimate a vine copula from the sample in each of the three
# standard forms. The variants share the sequential pair-copula
# selection; they differ only in the first-tree structure search:
# a general R-vine (maximum spanning tree), a D-vine (maximum
# spanning path) and a C-vine (star around a greedily chosen centre).
factory = otvine.VineCopulaFactory()
fitted = {}

# %%
# General R-vine fit
fitted["R-vine"] = factory.buildRVine(sample)
for edge in fitted["R-vine"].getEdges():
    conditioning = " | " + ", ".join(edge.conditioning) if edge.conditioning else ""
    print(f"{edge.first}-{edge.second}{conditioning}: {edge.copula}")
show_vine(fitted["R-vine"], "Fitted R-vine")

# %%
# D-vine fit (maximum spanning path)
fitted["D-vine"] = factory.buildDVine(sample)
for edge in fitted["D-vine"].getEdges():
    conditioning = " | " + ", ".join(edge.conditioning) if edge.conditioning else ""
    print(f"{edge.first}-{edge.second}{conditioning}: {edge.copula}")
show_vine(fitted["D-vine"], "Fitted D-vine")

# %%
# C-vine fit (star around a greedily chosen centre)
fitted["C-vine"] = factory.buildCVine(sample)
for edge in fitted["C-vine"].getEdges():
    conditioning = " | " + ", ".join(edge.conditioning) if edge.conditioning else ""
    print(f"{edge.first}-{edge.second}{conditioning}: {edge.copula}")
show_vine(fitted["C-vine"], "Fitted C-vine")

# %%
# Compare the forms by mean log-likelihood on the training sample
# and on the independent validation sample. None of the greedy
# fits recovers the true D-vine path: vine representations are
# not unique, and the sequential fits only greedily maximize each
# tree (preferring the strongest marginal pairs first). The
# ranking on one sample need not favour the most general form,
# since the full likelihood is never maximized jointly.
print(f"{'model':<14}{'train':>10}{'validation':>12}")
print(f"{'true D-vine':<14}"
      f"{true_copula.computeLogPDF(sample).computeMean()[0]:>10.4f}"
      f"{true_copula.computeLogPDF(validation_sample).computeMean()[0]:>12.4f}")
for form, distribution in fitted.items():
    print(f"{form:<14}"
          f"{distribution.computeLogPDF(sample).computeMean()[0]:>10.4f}"
          f"{distribution.computeLogPDF(validation_sample).computeMean()[0]:>12.4f}")
