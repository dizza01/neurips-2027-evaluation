# CLEVR · replay and partial observation

**Best supported use.** CLEVR supplies the strongest independent computational criterion in this audit. It can separate whether a claim is true in the original world, follows from a restricted observation, or matches a supplied answer. The demonstration operates on structured scenes. Pixel-based inference needs an additional argument about what the observer can see.

[Johnson et al., CVPR 2017](https://arxiv.org/abs/1612.06890) · [release](https://cs.stanford.edu/people/jcjohns/clevr/) · [generator](https://github.com/facebookresearch/clevr-dataset-gen) · [replay script](../../../scripts/profiling/clevr.py) · [counts and distributions](../../../outputs/statistics/clevr.json) · [field counts](../../../outputs/statistics/clevr_fields.csv)

## Observed structure

```text
no_images.zip / CLEVR_v1.0
  scenes/CLEVR_{split}_scenes.json → info + scenes[]
    [split, image_index] → objects[local offset], directions, relationships[relation][offset]
  questions/CLEVR_{split}_questions.json → info + questions[]
    [split, question_index] → image_index + image_filename → scene and PNG
    program[node offset] → inputs[earlier node], function, value_inputs → answer
```

Only train and validation contain public programs, answers and scene graphs. Object offsets are local to one graph. Each object carries colour, size, shape, material, rotation, 3D coordinates and projected centre. Left, right, front and behind link objects via adjacency lists. Camera directions include above and below. Projected centres provide no exhaustive visible extent or occlusion mask. There are no natural responses, clinical variables, patients, answerability labels or raters.

| Split | Questions and unique IDs | Images | Unique texts | Replayed | Disagreements |
|---|---:|---:|---:|---:|---:|
| Train | 699,989 | 70,000 | 608,607 | 699,989 | 0 |
| Validation | 149,991 | 15,000 | 140,448 | 149,991 | 0 |
| Test | 149,988 | 15,000 | 140,352 | — | — |

Each split has a median of ten questions per image, range 2–10. Zero repeated exact image/text pairs within a split and no shared filenames across splits. Filenames contain split names, so this check cannot establish pixel separation. Arithmetic and relational questions are correlated within scenes. Program lengths span 2–25 on both labelled splits. In validation, 35,422 terminate in counting, 20,196 in existence and 13,544 in a colour query. The JSON gives all terminal operations, template families, answer frequencies and object counts. Length alone does not capture branching or the size of intermediate sets.

## Local replay and construction limits

The released engine expects `nodes/type/side_inputs`. The adapter maps the supplied program fields, disables node-output caches and rebuilds the top-level mapping to avoid stale same-attribute caches after edits. It translates Boolean outputs to yes/no. All 849,980 labelled rows resolved to the intended image index and filename and reproduced their keys. This verifies the implementation against the generating formalism. The renderings have no independent human verification in this audit.

A high-control subset has a final colour query with no colour operator upstream. There are 3,198 such validation questions on 2,972 scenes. The object input to the terminal node identifies the target. Changing any colour leaves the selector invariant by construction. A new label for arbitrary object deletion would require rebuilding adjacency, checking unique descriptions and evaluating placement and visibility. Simple list deletion risks changing referents.

On 24 scenes, hiding the target colour admitted eight answer values. Hiding one other object's colour admitted exactly one. Replacing the target colour contradicted the original answer every time. Replacing the other colour preserved it. The code records all possible answers and the fixed candidate. The rule for defer applies only to non-singletons under this explicit observation model. Removing the whole image, with only a natural-language question visible, does not imply this finite completion domain. [Demonstration details](../transformation_feasibility.md)

**Inspection.** The 24 local samples include short zero counts, equalities, spatial filters, unions and multi-step comparisons. Examples 2 and 9 contrast a four-step count with a 20-step comparison. The full traces in `outputs/sample_records/clevr.md` distinguish zero count, false and invalid uniqueness. Twelve validation PNGs were retrieved by ZIP range, all from the colour intervention. The sample appendix pairs each original PNG with its source question and answer. Existing images allow fixed-image response and reference interventions. They cannot depict an edited scene merely because its JSON changed.

## Rendering decision

The [authors' rendering instructions](https://github.com/facebookresearch/clevr-dataset-gen/blob/main/image_generation/README.md) describe Blender 2.78c with bundled Python 3.5, scene assets, materials, placement, jitter and visibility checks. We inspected scene and question generation code, without installing Blender or running a renderer. For exact paired pixel changes reuse geometry, lighting, camera and randomness and confirm projected changes. Recreating arbitrary released scenes may require reconstruction of unrecorded rendering state. A prospective CPU pilot of 24 pairs is 48 renders. An **assumed** 30–300 seconds per image gives 24–240 serial minutes excluding setup and rejects. This is a budgeting scenario with no local timing evidence. Budget a separate compatibility pilot before committing to any pixel claim.
