import torch
from transformers import AutoTokenizer, AutoModel
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

MODEL = 'DeepChem/ChemBERTa-77M-MLM'
REVISION = 'ed8a5374f2024ec8da53760af91a33fb8f6a15ff'
SMILES = 'CCO'
OUT = 'chemberta_CCO_embedding_column.xlsx'

tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
model = AutoModel.from_pretrained(MODEL, revision=REVISION)
model.eval()
encoded = tokenizer(SMILES, return_tensors='pt')
with torch.no_grad():
    output = model(**encoded, output_hidden_states=True)

ids = encoded['input_ids'][0].tolist()
special = set(tokenizer.all_special_ids)
keep = torch.tensor([i not in special for i in ids])
embedding = output.last_hidden_state[0, keep].mean(dim=0).tolist()

wb = Workbook()
ws = wb.active
ws.title = 'Embeddings'
ws.append(['dimension', SMILES])
for i, value in enumerate(embedding):
    ws.append([i, value])

meta = wb.create_sheet('Metadata')
meta.append(['item', 'value'])
meta.append(['SMILES', SMILES])
meta.append(['model', MODEL])
meta.append(['revision', REVISION])
meta.append(['pooling', 'Last hidden state mean excluding [CLS]/[SEP]'])
meta.append(['embedding_dimension', len(embedding)])

for sheet in wb.worksheets:
    sheet.freeze_panes = 'A2'
    for cell in sheet[1]:
        cell.font = Font(name='Arial', bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='1F4E78')
        cell.alignment = Alignment(horizontal='center')
    for row in sheet.iter_rows():
        for cell in row:
            cell.font = Font(name='Arial', bold=cell.font.bold)
    sheet.column_dimensions['A'].width = 18
    sheet.column_dimensions['B'].width = 24

wb.save(OUT)
print(OUT)
