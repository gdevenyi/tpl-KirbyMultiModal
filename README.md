# ANTs' Kirby/MMRR Multi-Modal Brain Template

A multi-modal adult brain template built from the 42 scan sessions (21 healthy volunteers scanned
twice) of the Multi-Modal MRI Reproducibility Resource (MMRR / Kirby-21; Landman et al., 2011),
with brain masks, brain probability maps, six tissue priors, and multi-atlas cortical/subcortical
parcellations. Brian Avants and Nicholas Tustison constructed the template with ANTs (Advanced
Normalization Tools; Avants et al., 2010, 2011a) and distribute it as `KirbyMultiModal.zip` in
their Figshare record "ANTs/ANTsR Brain Templates"
(https://doi.org/10.6084/m9.figshare.915436.v2). Sister templates in TemplateFlow from the same
Figshare record are `NKI`, `OASIS30ANTs`, and `NKI10AndUnder`.

## Participants

42 MRI scan sessions (`KKI2009-01` through `KKI2009-42`; listed in
`tpl-KirbyMultiModal_participants.tsv`) acquired from 21 healthy adult volunteers (11 men, 10
women, aged 20 to 61 years) scanned twice on a 3 T Philips Achieva scanner at the F.M. Kirby
Research Center for Functional Brain Imaging, Kennedy Krieger Institute, Baltimore, MD (Landman
et al., 2011). The Figshare record lists the 42 session identifiers with age and sex without
identifying which pairs belong to the same participant.

## Methods

The multivariate template was built with ANTs symmetric groupwise normalization (SyGN; Avants et
al., 2010, 2011a; Tustison et al., 2014) across co-registered contrasts from the MMRR protocol.
Consistent with the ANTs cortical thickness pipeline (Tustison et al., 2014) and `tpl-NKI`, brain
extraction masks, brain probability maps (with and without the cerebellum), six tissue priors
(`CSF`, `CGM`, `WM`, `SGM`, `BS`, `CBM`), and 136-label multi-atlas parcellations were propagated
from the MICCAI 2012 Multi-Atlas Labeling Challenge atlases (Landman & Warfield, 2012; Wang et
al., 2013; Wang & Yushkevich, 2013).

Both the MALF (`desc-malf_dseg`, from `S_template_BrainCerebellum-malf.nii.gz`) and joint label
fusion (`desc-jlf_dseg`, from `S_templateJointLabels.nii.gz`) segmentations contain the exact 136
present labels of the MICCAI 2012 challenge evaluation (matching the non-empty labels of
`tpl-NKI_desc-malf_dseg.tsv`; the 65 unused zero-voxel entries from the full 201-entry challenge
list are omitted from the lookup tables); they differ at 204,331 voxels, so both are retained. Likewise, both six-class condensed tissue
segmentations (`desc-tissues_dseg` from `S_template_BrainCerebellum-malf_6Labels.nii.gz` and
`desc-tissuesJlf_dseg` from `S_templateJointLabels_6labels.nii.gz`) are retained. As in `tpl-NKI`,
their label indices 3 and 4 are swapped relative to `Priors/priors1..6`: label 3 is subcortical
gray matter (`SGM`, mean `priors4` = 0.83) and label 4 is white matter (`WM`, mean `priors3` =
0.86), as verified in `scripts/curate.py`.

The template coordinates are in native ANTs template space (not aligned to MNI152); the centroid
of the brain mask lies at (-101.2, -141.8, 141.3) mm in canonical RAS+ orientation.

## Files

All images are curated from `KirbyMultiModal.zip` via `scripts/curate.py`, reoriented losslessly
from upstream `RPS` storage to canonical `RAS+` on the exact world grid (170 × 256 × 256 voxels,
1.2 × 1.0 × 1.0 mm, origin [-202.8, -255.0, 0.0] mm), with NIfTI `sform_code` and `qform_code`
set to 5 (template) and spatial units set to millimeters:

| Files | Content |
|---|---|
| `res-1` `T1w` | T1-weighted average (`S_template3.nii.gz`, `int16` scaled with `scl_slope = max / 32767`) |
| `res-1` `desc-brain_T1w` | Brain-extracted T1-weighted average (`S_template3_BrainCerebellum.nii.gz`, `int16` scaled) |
| `res-1` `T2w` | T2-weighted average (`S_template5.nii.gz`, `int16` scaled) |
| `res-1` `PDw` | Proton density-weighted average (`S_template4.nii.gz`, `int16` scaled) |
| `res-1` `FLAIR` | FLAIR average (`S_template2.nii.gz`, `int16` scaled) |
| `res-1` `desc-brain_mask` | Brain mask including cerebellum (`S_template_BrainCerebellumMask.nii.gz`, `uint8` unscaled) |
| `res-1` `desc-BrainCerebellumExtraction_mask` | Dilated brain extraction mask (`S_template_BrainCerebellumExtractionMask.nii.gz`, `uint8` unscaled) |
| `res-1` `desc-BrainCerebellumRegistration_mask` | Registration mask (`S_templateExtractionMask.nii.gz`, `uint8` unscaled) |
| `res-1` `label-brain_probseg`, `label-brainNoCerebellum_probseg` | Brain probability maps with and without cerebellum (`float32`, clamped to [0, 1]) |
| `res-1` `label-{CSF,CGM,WM,SGM,BS,CBM}_probseg` | Six tissue priors (`Priors/priors1..6.nii.gz`, `int16` scaled with `scl_slope = max / 32767`) |
| `res-1` `desc-tissues_dseg`, `desc-tissuesJlf_dseg` | Six tissue class segmentations (`int16` unscaled, with `*_dseg.tsv`) |
| `res-1` `desc-malf_dseg`, `desc-jlf_dseg` | 136-label MICCAI 2012 segmentations (`int16` unscaled, with `*_dseg.tsv`) |

### Excluded Upstream Files

Three additional template channel volumes in `KirbyMultiModal.zip` (`S_template0.nii.gz`,
`S_template1.nii.gz`, and `S_template6.nii.gz`) are excluded because the upstream Figshare record
does not document their MRI contrast assignments (and `S_template1.nii.gz` spans outlier values
from -2651 to +2016 with brain median near 0.001). Assigning unverified BIDS modality suffixes
would risk mislabeling.

## License

The template is distributed under CC BY 4.0 (`CC-BY-4.0`, in `LICENSE`), the license recorded in
the DataCite and OAI-PMH metadata of the authors' Figshare record (Figshare's JSON API omits the
license field). Upstream source materials carry distinct terms: the MMRR / Kirby-21 scans were
distributed through NITRC under the BIRN Data License / non-commercial research terms (Landman
et al., 2011), and the MICCAI 2012 Multi-Atlas Labeling atlases from which the priors and label
images were derived were released under Creative Commons Attribution-NonCommercial (`CC-BY-NC`)
using OASIS scans distributed for non-commercial academic research. No upstream source states how
those source terms bear on the averaged template.

## References

- Avants BB, Yushkevich P, Pluta J, Minkoff D, Korczykowski M, Detre J, Gee JC (2010). The optimal
  template effect in hippocampus studies of diseased populations. NeuroImage 49(3):2457-2466.
  https://doi.org/10.1016/j.neuroimage.2009.09.062
- Avants BB, Tustison NJ, Song G, Cook PA, Klein A, Gee JC (2011a). A reproducible evaluation of
  ANTs similarity metric performance in brain image registration. NeuroImage 54(3):2033-2044.
  https://doi.org/10.1016/j.neuroimage.2010.09.025
- Avants BB, Tustison NJ, Wu J, Cook PA, Gee JC (2011b). An open source multivariate framework for
  n-tissue segmentation with evaluation on public data. Neuroinformatics 9(4):381-400.
  https://doi.org/10.1007/s12021-011-9109-y
- Avants B, Tustison N (2018). ANTs/ANTsR Brain Templates (v2) [Data set]. Figshare.
  https://doi.org/10.6084/m9.figshare.915436.v2
- Landman BA, Huang AJ, Gifford A, Vikram DS, Lim IAL, Farrell JAD, Bogovic JA, Hua J, Chen M,
  Jarso S, Smith SA, Joel S, Mori S, Pekar JJ, Barker PB, Prince JL, van Zijl PCM (2011).
  Multi-parametric neuroimaging reproducibility: A 3-T resource study. NeuroImage
  54(4):2854-2866. https://doi.org/10.1016/j.neuroimage.2010.11.047
- Landman B, Warfield S (2012). MICCAI 2012 workshop on multi-atlas labeling. In: MICCAI Grand
  Challenge and Workshop on Multi-Atlas Labeling. Nice, France: CreateSpace Independent Publishing
  Platform.
- Tustison NJ, Cook PA, Klein A, Song G, Das SR, Duda JT, Kandel BM, van Strien N, Stone JR, Gee
  JC, Avants BB (2014). Large-scale evaluation of ANTs and FreeSurfer cortical thickness
  measurements. NeuroImage 99:166-179. https://doi.org/10.1016/j.neuroimage.2014.05.044
- Wang H, Suh JW, Das SR, Pluta JB, Craige C, Yushkevich PA (2013). Multi-atlas segmentation with
  joint label fusion. IEEE Trans Pattern Anal Mach Intell 35(3):611-623.
  https://doi.org/10.1109/TPAMI.2012.143
- Wang H, Yushkevich PA (2013). Multi-atlas segmentation with joint label fusion and corrective
  learning: an open source implementation. Front Neuroinform 7:27.
  https://doi.org/10.3389/fninf.2013.00027
