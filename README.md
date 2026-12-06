# pancreas-ct-seg-bench

Benchmark of **publicly available** CT segmentation models on **public** pancreatic CT datasets.
Runs entirely on GitHub Actions (CPU).

- No imaging data are stored in this repository. Cases are downloaded from the official sources at run
  time and deleted when the job ends. Only numeric metrics are written to the job log.
- Only training-split cases of PanTS (IDs 1–9000) are used. The official test split (9001–9901) is never touched.
- No hospital or patient data are used.

## Models
| Model | Structures compared | Licence | Status |
|---|---|---|---|
| TotalSegmentator (task `total`) | aorta, pancreas, portal + splenic vein | Apache-2.0 | running |

Further models are added only after their licence and training data have been checked for overlap with the
evaluation cases; results with overlap are flagged as contaminated.

## Data
- **PanTS** – Li W. et al., *PanTS: The Pancreatic Tumor Segmentation Dataset*, NeurIPS 2025 Datasets & Benchmarks.
  https://github.com/MrGiovanni/PanTS – used for non-commercial research under the dataset's own licence.

## Software
- **TotalSegmentator** – Wasserthal J. et al., Radiology: Artificial Intelligence 2023. https://github.com/wasserth/TotalSegmentator

© 2026 Artur Rebelo. Workflow code in this repository: all rights reserved unless stated otherwise.
Third-party models and data remain under their own licences.
