import logging
logging.getLogger("root").setLevel(logging.ERROR)

import re
import gradio as gr
from funasr import AutoModel

models = {
    "paraformer": AutoModel(
        model="iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch",
        vad_model="fsmn-vad",
        punc_model="ct-punc",
        spk_model="cam++",
        disable_update=True,
    ),
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

body { background: #f8fafc; font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important; color: #1e293b; }
.gradio-container { max-width: 960px !important; margin: auto !important; font-size: 15px; }
.gradio-container * { font-family: inherit; }

.header { text-align: center; padding: 28px 0 6px; }
.header h1 { color: #0f172a; font-size: 30px; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
.header p { color: #475569; font-size: 15px; margin: 6px 0 0; font-weight: 400; }
.header blockquote { color: #475569 !important; border-left-color: #cbd5e1 !important; }

.model-select { margin: 10px auto 0; max-width: 520px; font-size: 15px; }
.model-select fieldset { border: 1px solid #e2e8f0 !important; border-radius: 12px !important; background: #ffffff !important; }
.model-select legend { color: #0f172a !important; font-weight: 600 !important; font-size: 15px !important; }
.model-select label { color: #0f172a !important; font-size: 15px !important; font-weight: 500; }
.model-select label span { color: #0f172a !important; }

.upload-box { border: 2px dashed #cbd5e1 !important; border-radius: 16px !important; background: #ffffff !important; font-size: 15px; }
.upload-box:hover { border-color: #6366f1 !important; background: #f1f5f9 !important; }
.upload-box label { color: #0f172a !important; font-weight: 600 !important; font-size: 15px !important; }

.srt-output label { color: #0f172a !important; font-weight: 600 !important; font-size: 15px !important; }
.srt-output textarea {
    font-family: "SF Mono", "Menlo", "Consolas", "Liberation Mono", monospace !important;
    font-size: 13px !important;
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    line-height: 1.7 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
}
.srt-output textarea::placeholder { color: #94a3b8 !important; }

.btn-row { display: flex; gap: 12px; justify-content: center; }
.btn-primary button {
    background: #6366f1 !important; border: none !important; color: #ffffff !important;
    font-weight: 600 !important; font-size: 15px !important;
    border-radius: 10px !important; padding: 12px 32px !important; transition: all 0.2s !important;
}
.btn-primary button:hover { background: #4f46e5 !important; transform: translateY(-1px); box-shadow: 0 4px 16px rgba(99,102,241,0.3) !important; }

.btn-download button {
    background: #ffffff !important; border: 1px solid #e2e8f0 !important; color: #334155 !important;
    font-weight: 500 !important; font-size: 15px !important;
    border-radius: 10px !important; padding: 12px 32px !important; transition: all 0.2s !important;
}
.btn-download button:hover { border-color: #6366f1 !important; color: #4f46e5 !important; background: #f1f5f9 !important; }

.status-bar { text-align: center; color: #94a3b8; font-size: 13px; padding: 8px; font-weight: 400; }
.tips { text-align: center; color: #94a3b8; font-size: 13px; padding: 0 0 12px; font-weight: 400; }
.tips p { color: #94a3b8 !important; }

footer { visibility: hidden; }
"""


def strip_tags(text):
    return re.sub(r"<\|[^|]+\|>", "", text).strip()


def sec_to_srt_time(seconds):
    ms = int((seconds - int(seconds)) * 1000)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(result):
    if isinstance(result, list) and len(result) > 0:
        r = result[0]
    else:
        return ""
    if isinstance(r, dict) and "sentence_info" in r:
        segs = r["sentence_info"]
    else:
        segs = []
    if not segs:
        return "未检测到语音内容"

    lines = []
    for i, seg in enumerate(segs, 1):
        start_ms = seg.get("start", 0)
        end_ms = seg.get("end", 0)
        text = strip_tags(seg.get("sentence", seg.get("text", "")))
        spk = seg.get("spk", "")
        spk_label = f"[SPEAKER_{spk}] " if spk not in ("", None) else ""
        t_start = sec_to_srt_time(start_ms / 1000)
        t_end = sec_to_srt_time(end_ms / 1000)
        lines.append(f"{i}")
        lines.append(f"{t_start} --> {t_end}")
        lines.append(f"{spk_label}{text}")
        lines.append("")
    return "\n".join(lines)


def get_model(model_choice):
    if model_choice == "sensevoice":
        if "sensevoice" not in models:
            models["sensevoice"] = AutoModel(
                model="iic/SenseVoiceSmall",
                vad_model="fsmn-vad",
                spk_model="cam++",
                disable_update=True,
            )
        return models["sensevoice"]
    return models["paraformer"]


def recognize(audio_path, model_choice):
    if audio_path is None:
        return "", "", gr.update(visible=False)

    model = get_model(model_choice)
    raw = model.generate(input=audio_path)
    srt = build_srt(raw)

    import tempfile, os
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".srt", delete=False, encoding="utf-8")
    tmp.write(srt)
    tmp.close()
    return srt, tmp.name, gr.update(visible=True)


with gr.Blocks(css=CSS, title="FunASR · SRT 字幕生成") as demo:
    srt_file = gr.State("")

    with gr.Row(elem_classes="header"):
        gr.Markdown("""
        # 🎙️ FunASR SRT 字幕生成
        > 上传音频 → 语音识别 → 说话人分离 → 一键导出 SRT 字幕
        """)

    model_choice = gr.Radio(
        choices=[
            ("Paraformer-Large（中文优，带原生日志戳）", "paraformer"),
            ("SenseVoice-Small（多语言，识别更准）", "sensevoice"),
        ],
        value="paraformer",
        label="选择识别模型",
        elem_classes="model-select",
    )

    audio_input = gr.Audio(
        type="filepath",
        label="上传音频文件",
        elem_classes="upload-box",
    )

    with gr.Row(elem_classes="btn-row"):
        run_btn = gr.Button("开始识别", elem_classes="btn-primary", variant="primary")

    srt_output = gr.Textbox(
        label="SRT 字幕预览",
        lines=16,
        elem_classes="srt-output",
        placeholder="识别结果将在此显示...",
    )

    with gr.Row(elem_classes="btn-row"):
        download_btn = gr.DownloadButton(
            "下载 SRT 文件",
            elem_classes="btn-download",
            visible=False,
            variant="secondary",
        )

    gr.HTML("""<div class="tips">模型切换后首次使用需下载，请耐心等待</div>""")
    gr.HTML("""<div class="status-bar">Powered by FunASR · Paraformer · SenseVoice · CAM++ · FSMN-VAD</div>""")

    run_btn.click(
        fn=recognize,
        inputs=[audio_input, model_choice],
        outputs=[srt_output, srt_file, download_btn],
    )

    download_btn.click(
        fn=lambda fp: fp,
        inputs=[srt_file],
        outputs=[download_btn],
    )


demo.launch(server_name="127.0.0.1", server_port=7860)
