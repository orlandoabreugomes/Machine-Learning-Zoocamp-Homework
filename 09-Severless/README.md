# ML Zoomcamp 2026 – Homework 9: Serverless Deep Learning

A hair-type classifier (`straight` vs. not straight) packaged behind an AWS Lambda handler and run locally in the Lambda container.

The model and the sample image are frozen by SHA-256 checksums in `asset_manifest.json`. All answers use the provided reference ONNX model.

---

## Files

| File | Purpose |
|---|---|
| `asset_manifest.json` | URLs and SHA-256 checksums of the model, its weights and the sample image |
| `download_assets.sh` | Downloads the assets and checks them against the manifest |
| `Q1.py` | Inspects the ONNX graph (input/output names and shapes) |
| `predict_local.py` | Preprocesses the sample image and runs the model locally |
| `lambda_function.py` | Lambda handler: downloads an image from `image_url` and returns the prediction |
| `smoke_test.py` | Quick check of `lambda_function.predict_image_url` without Docker |
| `Dockerfile` | Lambda container image (`public.ecr.aws/lambda/python:3.13`, pinned by digest) |
| `requirements.txt` | Packages for the local environment |
| `requirements-lambda.txt` | Packages installed in the Lambda image (same pinned versions) |

The model files (`*.onnx`, `*.onnx.data`) and `sample.jpeg` are **not stored in Git**. They are public and are downloaded with `download_assets.sh`.

---

## 1. Download and verify the assets

```bash
bash download_assets.sh
```

Expected:

```
  OK        hair_classifier_v1.onnx
  OK        hair_classifier_v1.onnx.data
  OK        sample.jpeg
```

The model is split in two files: `hair_classifier_v1.onnx` (graph) and `hair_classifier_v1.onnx.data` (weights, ~80 MB). Both must stay in the same folder with these exact names.

## 2. Local environment

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 3. Run locally

```bash
python Q1.py            # model inputs and outputs
python predict_local.py # preprocessing + prediction
python smoke_test.py    # same prediction through lambda_function.py
```

## 4. Run in the Lambda container

Build and start the container:

```bash
docker build -t mlzoomcamp-2026-serverless .
docker run --rm -p 9000:8080 mlzoomcamp-2026-serverless
```

In another terminal, send a request:

```bash
curl -s -XPOST 'http://localhost:9000/2015-03-31/functions/function/invocations' \
  -H 'Content-Type: application/json' \
  -d '{"image_url":"https://habrastorage.org/webt/yf/_d/ok/yf_dokzqy3vcritme8ggnzqlvwa.jpeg"}'
```

Response:

```json
{"statusCode": 200, "headers": {"Content-Type": "application/json"}, "body": "{\"straight_probability\": 0.727697, \"straight\": true}"}
```

The prediction is inside `body`, as a JSON string.

---

## Preprocessing

The preprocessing is part of the model interface and must match exactly:

1. Convert to **RGB**
2. Resize to **200×200** with **bilinear** interpolation
3. Convert to `float32` and divide by 255
4. Normalize with ImageNet mean `[0.485, 0.456, 0.406]` and std `[0.229, 0.224, 0.225]`
5. Transpose to channels first and add a batch axis → shape `(1, 3, 200, 200)`

---

## Answers

| Question | Answer |
|---|---|
| Q1 – Output node name | `output` |
| Q2 – Target size in `prepare_image` | `200x200` |
| Q3 – First R value, `tensor[0, 0, 0, 0]` | `-1.056` |
| Q4 – Model output for the sample image (local) | `0.728` |
| Q5 – Base image of the Dockerfile | `public.ecr.aws/lambda/python:3.13` |
| Q6 – `straight_probability` from the Lambda container | `0.728` (same as Q4) |

**Q7 – Practical use.** A practical use of AWS Lambda is to keep machine learning models online without running a server all the time. You pay only when the model is called, and it scales automatically with the number of requests. This makes it a good fit for prototypes, small applications, and models with irregular traffic, such as an image classifier behind an API.

---

## Note: the model output is a logit

The ONNX graph is `Conv → ReLU → MaxPool → Flatten → Linear → ReLU → Linear → output`, with **no Sigmoid** at the end. The value returned as `straight_probability` is therefore a raw score (logit), not a calibrated probability. For the sample image it falls between 0 and 1 (0.728), but other images could give values outside that range, which would fail the `0 <= p <= 1` check in `smoke_test.py`. Applying a sigmoid would give about 0.674.

The answers above use the reference output as given, as the homework requires.
