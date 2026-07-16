import torch
import numpy as np

# الطول الذي تدرب عليه الموديل
TARGET_LENGTH = 15360

def preprocess_signal(signal):
    # تحويل القائمة إلى numpy array
    x = np.array(signal, dtype=np.float32)

    # إذا الإشارة أقصر → نضيف أصفار حتى تصل للطول المطلوب
    if len(x) < TARGET_LENGTH:
        pad_length = TARGET_LENGTH - len(x)
        x = np.pad(x, (0, pad_length), mode='constant')

    # إذا الإشارة أطول → نقصّها
    elif len(x) > TARGET_LENGTH:
        x = x[:TARGET_LENGTH]

    # تحويل إلى Tensor بالشكل المطلوب للموديل: [1, 1, length]
    x = torch.tensor(x, dtype=torch.float32).unsqueeze(0).unsqueeze(0)

    return x