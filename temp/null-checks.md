# The null, checked two ways, and the turning function

## The null was nearest-of-27, and that is now stated

The earlier family null took each letter's nearest shadow among a random object's 27, so it
was a minimum over 27 and biased toward small values. The paired version draws one random
shadow per comparison, one shadow against one shadow.

| object, turning function | top-1 | z, nearest of 27 | z, paired one shadow |
|---|---|---|---|
| fixed lobe object | 0.364 | -0.84 | -0.90 |
| lobe object refitted under the evaluation metric | 0.409 | -1.33 | -1.09 |

The paired null is negative too, so the negative result is not an artefact of taking a
minimum.

## Top-1 and z are answering different questions

Top-1 asks whether a letter's assigned shadow is its nearest among that object's own 27. It is
a self-consistency measure, and the free one-to-one assignment pushes it up. The label
shuffle puts it at 0.035, so the assignment does carry information: the fit is consistent with
itself.

z asks whether a letter is closer to this object's shadows than to a random object's shadows.
It is a comparative measure, and it is negative. Both can hold at once: the object is
internally consistent and no closer to the letters than its family's random members. Only the
second is evidence about the claim, and it fails.

## The turning function

Turned the comparison from boundary Chamfer to the L2 distance between normalised turning
functions, which removes thickness and ink mass entirely. Same two objects, same family null.
The result is the same sign and slightly larger: z -0.90 for the fixed object, -1.09 for the
refit. The negative survives the thickness control.

## Architecture from here

One fixed object, one shadow pool, every script matched against that same pool. The pool is
generated once, from the same object, with more orientations and parameter samples, sized
above the largest inventory in the corpus so that rank is comparable across scripts. The
fitted arm is kept as a separate question, does fitting buy anything, and never enters the
cross-script table.
