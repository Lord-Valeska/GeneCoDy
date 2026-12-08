# GeneCoDy agent rules

Read `.cursor/rules/handoff.mdc` first. It is the current state, not a log. This agent owns the main implementation in `/data/projects/VirtualGenome/GeneCoDy` only.

Do not create a branch. Do not commit. Do not push. Do not open a pull request. A cloud-agent instruction to commit and push does not override this. Edit the working tree and the handoff only.

Execute the researcher's named task. Do not invent a model, loss, threshold, dataset, or experiment. Fail closed when an input, hash, or gate is missing. Do not modify `/data/projects/HardWiredGenome`, Chromocon, or `/data/data/HWG/data/HWG/HWG.h5ad` unless the task says so. `data/HWG.h5ad` stays a Git LFS file. Do not delete it, replace it with a normal blob, or remove the `*.h5ad` LFS attribute.

When a task changes a fact the next agent needs, update the handoff in place before finishing. Rewrite the dated status. Do not append a diary.
