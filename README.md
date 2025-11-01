# 🛒 SAQ Demo - Contextually Aware E-Commerce QA

Standalone Query (SAQ) Demo dựa trên bài báo nghiên cứu **"Contextually Aware E-Commerce Product Question Answering using RAG"** (Praveen Tangarajan et al., arXiv:2508.01990v1).

## 🎯 Quick Start

### **1. Install Dependencies:**
```bash
pip install -r docs/requirements.txt
```

### **2. Run Web Interface:**
```bash
streamlit run web/simple_streamlit_demo.py --server.port 8503
# Access: http://localhost:8503
```

### **3. Run CLI Demo:**
```bash
python demos/auto_demo.py
```

## 📁 Project Structure

```
contextual-answering-using-rag/
│
├── core/                    # Core implementation
│   ├── final_saq_demo.py   # Main SAQ với hybrid approach
│   ├── saq_module.py       # Original SAQ module
│   ├── dataset_demo.py     # Dataset và evaluation
│   └── rag_pipeline.py     # Complete RAG pipeline
│
├── web/                     # Web interface
│   └── simple_streamlit_demo.py
│
├── demos/                   # Demo files
│   └── auto_demo.py
│
├── docs/                    # Documentation
│   ├── README.md
│   ├── ACCESS_DEMO.md
│   ├── HUGGINGFACE_TOKEN_GUIDE.md
│   ├── CLEAN_PROJECT.md
│   ├── PROJECT_STRUCTURE.md
│   └── requirements.txt
│
├── .gitignore
└── README.md (this file)
```

## 🚀 Features

- ✅ SAQ generation với Hugging Face models
- ✅ Rule-based approach (66.7% accuracy)
- ✅ Hybrid approach (Rule + HF)
- ✅ Web interface với Streamlit
- ✅ Hugging Face token support
- ✅ Dataset testing và evaluation

## 📚 Documentation

Chi tiết xem trong `docs/`:
- `docs/README.md` - Full documentation
- `docs/ACCESS_DEMO.md` - Access guide
- `docs/HUGGINGFACE_TOKEN_GUIDE.md` - Token guide
- `docs/PROJECT_STRUCTURE.md` - Structure details

## 🔧 Usage

### **Core Implementation:**
```python
from core.final_saq_demo import FinalSAQ
from core.saq_module import SAQModule
from core.dataset_demo import SAQDataset
from core.rag_pipeline import RAGPipeline

# Hybrid approach (recommended)
saq = FinalSAQ("gpt2", use_hf=True)
result = saq.generate_saq(history, query)
```

### **With Hugging Face Token:**
```python
import os
os.environ["HF_TOKEN"] = "your_token_here"

from core.final_saq_demo import FinalSAQ
saq = FinalSAQ("Qwen/Qwen1.5-0.5B", use_hf=True)
```

## 📊 Performance

- **Rule-based**: 66.7% accuracy, < 0.01s
- **Hybrid**: 66.7% accuracy, 0.3-0.8s
- **Models**: GPT-2, GPT-2 Medium, Qwen1.5-0.5B

## 🎯 Models Supported

- **GPT-2**: Public model, no token needed
- **GPT-2 Medium**: Public model, no token needed
- **Qwen1.5-0.5B**: Gated model, token recommended

## 📖 References

- **Paper**: "Contextually Aware E-Commerce Product Question Answering using RAG"
- **Authors**: Praveen Tangarajan et al.
- **arXiv**: 2508.01990v1

## 📝 License

MIT License

---
**Demo hoàn toàn dựa trên bài báo nghiên cứu và implement đúng kiến trúc SAQ với Hugging Face models!**
