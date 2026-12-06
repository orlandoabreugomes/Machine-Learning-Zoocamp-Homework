import onnxruntime as ort

session = ort.InferenceSession("hair_classifier_v1.onnx")

print("Inputs:")
for i in session.get_inputs():
    print("  name:", i.name, "| shape:", i.shape, "| type:", i.type)

print("Outputs:")
for o in session.get_outputs():
    print("  name:", o.name, "| shape:", o.shape, "| type:", o.type)
