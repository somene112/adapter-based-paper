#quick_predict.py
from pathlib import Path
from afp_infer import predict_ids

print(
    predict_ids(
        model_path=Path("checkpoints/afp_best.pt"),
        data_dir=Path("data"),
        a_id="CT_TXT_part1_200.zip::Chi_thi_0064.txt:10",
        b_id="CT_TXT_part1_200.zip::Chi_thi_0064.txt:11",
    )
)