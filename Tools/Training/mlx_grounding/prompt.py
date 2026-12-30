from pathlib import Path
import textwrap
manual=textwrap.dedent((Path(__file__).resolve().parents[3]/'iOS/App/MindWords.swift').read_text().split('#"""\n')[1].split('"""#')[0]).rstrip()
def prompt(task):
    plain=task[:1500].replace('<|','< |')
    return '<|im_start|>system\n'+manual+'\n<|im_end|>\n<|im_start|>user\n<|vision_start|><|image_pad|><|vision_end|>Task:\n'+plain+'\n\nHistory:<|im_end|>\n<|im_start|>assistant\n<think>\n</think>\n\n<summary>'
