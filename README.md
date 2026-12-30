# Neural Gated Fusion for chest radiographs and clinical context

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460580.svg)](https://doi.org/10.5281/zenodo.25460580)

Code for the paper **"Adaptive Multimodal Fusion in Radiology: Dynamic Balancing of Visual Findings and Clinical Context"** (PLOS Digital Health, manuscript under revision).

The study compares ways of combining a chest radiograph with the clinical text available when it is requested (age, sex, heart rate, oxygen saturation and clinical indication) to predict the diagnoses recorded for the hospital stay. It evaluates unimodal baselines, late fusion, early (concatenation) fusion and a gated fusion (*Neural Gated Fusion*, an adaptation of the Gated Multimodal Unit of Arevalo et al.), with 3 image encoders (ViT, ResNet50, VGG16) and 3 text encoders (ClinicalBERT, BioBERT, Biomed-RoBERTa), plus ablations, a BiomedCLIP baseline and input-degradation analyses.

- **Task:** multilabel classification of 5 classes: heart failure, pulmonary infection, COPD/asthma, pulmonary embolism and *no target diagnosis* (admissions with none of the four; this does not mean healthy patients).
- **Labels:** any discharge ICD-10 diagnosis of the admission. This is diagnostic classification, not early detection.
- **Protocol:** patient-level split 72/8/20 (no patient in more than one partition); 24 models x 5 seeds (42-46) = 120 runs; AdamW, lr 2e-5, batch 32, up to 15 epochs, early stopping on validation macro F1; statistics with a patient-level cluster bootstrap.

## What is in this repository

| Path | Content |
|---|---|
| `notebooks/00_cohorte_exacta.ipynb` | Cohort construction: labels recomputed from the MIMIC-IV diagnoses (ICD-9 + ICD-10 code families), inclusion rule, selection of the control radiographs, construction of the clinical text (age, sex, heart rate, oxygen saturation, indication). Starts from an initial extraction table that is **not** distributed (see below) |
| `notebooks/01_dataset_y_split.ipynb` | Removal of report fragments, keyword masking and the patient-level 72/8/20 split (`StratifiedGroupKFold`, seed chosen among 60 by label and size balance only, never by model results) |
| `notebooks/02_entrenamiento.ipynb` | Training of the 24 main configurations x 5 seeds; saves probabilities, gate values and weights |
| `notebooks/05a_analisis_sin_reentrenar.ipynb` | CPU analysis of saved predictions: confidence intervals, gate by pathology, encoder compatibility, thresholds |
| `notebooks/05b_experimentacion_adicional.ipynb` | Ablations (fixed 0.5/0.5 gate, per-label gate), BiomedCLIP baseline, input degradation |
| `notebooks/06_experimentacion_final.ipynb` | Less-masked text analysis, paired contrasts, per-dimension gate analysis |
| `masking/masking_rules.py` | Dictionary of regular expressions and the two functions used to remove radiology-report fragments from the indication text and to mask explicit mentions of the target diseases (`[MASK]`); no patient data |
| `data/splits_ids_only.csv` | Identifiers (`subject_id`, `hadm_id`, `study_id`, `dicom_id`) and partition (`train` / `val` / `test`) of the 25,245 radiographs; no clinical text and no labels |

Notebook `00` starts from an initial extraction table (`dataset_25k_multimodal_enriquecido.csv`) that contains MIMIC-derived clinical text and therefore cannot be distributed, so the cohort cannot be regenerated from this repository alone. The 25,245 radiographs of the cohort and the partition of each one are given in `data/splits_ids_only.csv`, without text or labels; the cohort, the text template and the masking rules are also described in the Methods of the paper. The notebooks contain no patient data and their saved outputs were removed.

## Data sources and versions

All of them require PhysioNet credentialed access (see <https://mimic.mit.edu/docs/gettingstarted/>):

| Resource | Version | Use | DOI |
|---|---|---|---|
| MIMIC-IV (hosp) | 2.2 | admissions, diagnoses, patients | 10.13026/6mm1-ek67 |
| MIMIC-IV-ED | 2.2 | emergency department stays and triage | 10.13026/5ntk-km72 |
| MIMIC-CXR-JPG | 2.1.0 | radiographs and metadata | 10.13026/jsn5-t979 |
| MIMIC-CXR | 2.1.0 | free-text radiology reports (indication text) | 10.13026/4jqj-jw95 |

The notebooks have Spanish code comments and messages (the explanatory text is in English) and were run on Google Colab; paths follow the layout `/content/drive/MyDrive/MIMIC_PROJECT/...`. Change `BASE` in the configuration cell of each notebook to use your own folder. Saved outputs were removed from the notebooks.

## What is **not** in this repository

The study uses MIMIC-IV, MIMIC-IV-ED, MIMIC-CXR-JPG and MIMIC-CXR. These are credentialed-access resources distributed by PhysioNet under a data use agreement that prohibits redistribution. For that reason the repository does **not** contain radiographs, clinical text, the CSV files with text or any other record-level clinical data.

## Reproducing the results

The notebooks start from the partitioned tables of the study (train / validation / test files with the radiographs, the text and the labels), which cannot be distributed (see above). Users with PhysioNet credentials can retrieve the records from the identifiers in `data/splits_ids_only.csv`, assign each radiograph to its partition, and follow notebooks `00` and `01` to see how the labels, the text and the masking were built.

Once the tables and the 224 x 224 image cache are available, the notebooks are run in this order: `00` and `01` (cohort and split), `02` (training of the 24 main configurations x 5 seeds), `05b` and `06` (additional experiments) and `05a` (analysis of the saved predictions; it can also be run after `02` and run again once `05b` and `06` have produced their outputs, because it reuses them). The training notebooks compute the MD5 of the `splits_ids_only.csv` they use (the file in `data/` has the identifier and partition columns of that file) and refuse to mix runs trained with a different split. The labels are not distributed: they can be recomputed by credentialed users from the MIMIC-IV diagnoses with the code families listed in the paper.

A GPU (A100/H100; an L4 is enough) is needed for `02`, `05b` and `06`. `05a` runs on CPU.

## Requirements

See `requirements.txt`. Pretrained encoders are downloaded at run time: ViT (`google/vit-base-patch16-224-in21k`), ClinicalBERT (`emilyalsentzer/Bio_ClinicalBERT`), BioBERT (`dmis-lab/biobert-base-cased-v1.1`), Biomed-RoBERTa (`allenai/biomed_roberta_base`) and BiomedCLIP (`microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224`) from the Hugging Face Hub; ResNet50 and VGG16 from torchvision.

## Citation

If you use this code, please cite this repository (DOI: [10.5281/zenodo.25460580](https://doi.org/10.5281/zenodo.25460580); see also `CITATION.cff`) and the paper (reference to be completed on publication).

## License

The code is released under the MIT License (see `LICENSE`). The license does not cover MIMIC data, which are subject to the PhysioNet credentialed health data license.

## Contact

Carlos Moreno García (corresponding author), Universidad de Huelva, carlos.moreno@dti.uhu.es. Co-authors: Jacinto Mata Vázquez and Victoria Pachón Álvarez (Research Group I2C, Universidad de Huelva).
