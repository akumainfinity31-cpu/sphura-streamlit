"""Free, local study answers using a small public FLAN-T5 model.

The model is downloaded once per server cache. Questions stay in the app process.
"""
import threading

import numpy as np
import streamlit as st

MODEL = "Xenova/flan-t5-small"


@st.cache_resource(show_spinner=False)
def load_model():
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download
    from tokenizers import Tokenizer

    def download(filename):
        return hf_hub_download(MODEL, filename, token=False)

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    encoder = ort.InferenceSession(download("onnx/encoder_model_quantized.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    decoder = ort.InferenceSession(download("onnx/decoder_model_quantized.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(download("tokenizer.json"))
    tokenizer.enable_truncation(max_length=384)
    return encoder, decoder, tokenizer, threading.Lock()


def ask_study(prompt, history=None):
    """Generate a short answer locally. The small model can make mistakes."""
    try:
        encoder, decoder, tokenizer, lock = load_model()
        context = "\n".join(m["content"] for m in (history or [])[-2:])
        instruction = (
            "Answer this Class 12 study question clearly and briefly. "
            "Use the requested answer format.\n"
            + (f"Previous exchange: {context[:500]}\n" if context else "")
            + prompt[:2200]
        )
        with lock:
            encoded = tokenizer.encode(instruction)
            ids = np.array([encoded.ids], dtype=np.int64)
            mask = np.array([encoded.attention_mask], dtype=np.int64)
            encoder_inputs = {"input_ids": ids, "attention_mask": mask}
            hidden = encoder.run(None, {i.name: encoder_inputs[i.name] for i in encoder.get_inputs()})[0]

            # T5 starts decoding with its padding token and stops at token 1.
            output_ids = [0]
            for _ in range(80):
                values = {
                    "input_ids": np.array([output_ids], dtype=np.int64),
                    "decoder_input_ids": np.array([output_ids], dtype=np.int64),
                    "encoder_hidden_states": hidden,
                    "encoder_attention_mask": mask,
                }
                feeds = {i.name: values[i.name] for i in decoder.get_inputs()}
                logits = decoder.run(None, feeds)[0]
                next_id = int(np.argmax(logits[0, -1, :]))
                if next_id == 1:
                    break
                output_ids.append(next_id)
            answer = tokenizer.decode(output_ids, skip_special_tokens=True).strip()
        if not answer:
            raise ValueError("Empty answer")
        return answer
    except Exception as exc:
        raise RuntimeError("The free study model could not start. Please try again later.") from exc
