import torch
from model_architecture import CNNLSTMSeizureNet

# إنشاء الموديل 
model = CNNLSTMSeizureNet(input_channels=1, num_classes=3)


state = torch.load("final_seizure_model_patience7.pth", map_location="cpu")

# تحميل الوزنات داخل الموديل
model.load_state_dict(state)

# وضع الموديل في وضع التنبؤ
model.eval()
