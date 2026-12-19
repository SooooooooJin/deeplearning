import torch
from transformers import AutoTokenizer, AutoModel

model_id = 'DeepChem/ChemBERTa-77M-MLM'
revision = 'ed8a5374f2024ec8da53760af91a33fb8f6a15ff'
tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
model = AutoModel.from_pretrained(model_id, revision=revision)
model.eval()

smiles = 'CCO'
encoded = tokenizer(smiles, return_tensors='pt')
print('tokens =', tokenizer.convert_ids_to_tokens(encoded['input_ids'][0]))
print('input_ids =', encoded['input_ids'][0].tolist())
with torch.no_grad():
    out = model(**encoded, output_hidden_states=True)

print('embedding shape =', tuple(out.hidden_states[0].shape))
for i, h in enumerate(out.hidden_states):
    print(f'layer {i} shape = {tuple(h.shape)}')
    print(f'layer {i} token first3 =')
    print(h[0, :, :3].tolist())

special = set(tokenizer.all_special_ids)
mask = torch.tensor([i not in special for i in encoded['input_ids'][0].tolist()])
mean_vec = out.last_hidden_state[0, mask].mean(dim=0)
print('mean_without_special shape =', tuple(mean_vec.shape))
print('mean_without_special first6 =', mean_vec[:6].tolist())
