# AFP Colab Reproducibility Demo

This folder supports a quick Google Colab run for the Vietnamese legal contradiction detection AFP model. It verifies checkpoint loading, fixed-example inference, sample evaluation, raw-text prediction, and a small benchmark. It does not retrain the model.

## Build the package

From the repository root, create a small package with the AFP no-FiLM checkpoint:

```bash
python scripts/make_colab_package.py \
  --checkpoint checkpoints_ablation/no_film/best.pt \
  --data_dir data \
  --out_dir colab_package_out \
  --n_eval 200 \
  --n_examples 4 \
  --model_variant afp_no_film \
  --seed 42 \
  --embedding_model_name intfloat/multilingual-e5-base \
  --d_model 1024 \
  --adapter_layers 2
```

The script writes `colab_package_out/afp_repro_package.zip`.

## Run in Google Colab

1. Create or use a Google account for the reproducibility folder.
2. Upload `afp_repro_package.zip` to `MyDrive/AFP_Legal_Contradiction_Reproducibility/`.
3. Open `AFP_Legal_Contradiction_Demo.ipynb` in Google Colab.
4. Select `Runtime -> Run all`.

Manual upload is also supported by the notebook if the Drive file is not present.

## Expected outputs

- model parameter count
- predictions on fixed examples
- sample evaluation metrics
- optional raw-text prediction
- mini benchmark output

The sample evaluation metrics only verify that the evaluation code path runs on the small packaged sample. They are not paper metrics and should not be presented as evidence of model quality.

## Known limitations

- The quick demo does not regenerate the synthetic dataset.
- The quick demo does not retrain AFP.
- Full-paper metrics require the full dataset and checkpoints.
- Colab benchmark numbers may differ from paper numbers.
