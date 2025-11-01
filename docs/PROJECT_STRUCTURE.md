# 📁 SAQ Demo - Project Structure

## 🎯 **Clean Structure Overview**

```
contextual-answering-using-rag/
│
├── 🎯 core/                    # Core Implementation (4 files)
│   ├── __init__.py            # Module exports
│   ├── final_saq_demo.py      # Main SAQ với hybrid approach (Rule + HF)
│   ├── saq_module.py          # Original SAQ module với OpenAI API
│   ├── dataset_demo.py        # Dataset và evaluation từ bài báo
│   └── rag_pipeline.py        # Complete RAG pipeline với SAQ integration
│
├── 🌐 web/                      # Web Interface (1 file)
│   └── simple_streamlit_demo.py  # Simple web interface (port 8503)
│
├── 🚀 demos/                    # Demo Files (1 file)
│   └── auto_demo.py           # Auto command line demo (recommended)
│
├── 📚 docs/                     # Documentation (6 files)
│   ├── README.md              # Main documentation
│   ├── ACCESS_DEMO.md         # Access guide và URLs
│   ├── HUGGINGFACE_TOKEN_GUIDE.md  # Hugging Face token guide
│   ├── CLEAN_PROJECT.md       # Clean structure documentation
│   ├── PROJECT_STRUCTURE.md   # This file
│   └── requirements.txt      # Python dependencies
│
├── 🔧 Configuration
│   ├── .gitignore            # Git ignore rules
│   └── README.md             # Root README (quick start)
```

## 📊 **File Descriptions**

### 🎯 **Core Implementation**

#### `final_saq_demo.py` ⭐
- **Purpose**: Main SAQ implementation với hybrid approach
- **Features**: 
  - Rule-based SAQ cho simple cases
  - Hugging Face models cho complex cases
  - Automatic fallback
- **Usage**: `from final_saq_demo import FinalSAQ`

#### `saq_module.py`
- **Purpose**: Original SAQ module với OpenAI API
- **Features**: 
  - OpenAI API integration
  - Few-shot prompting
  - Rule-based fallback
- **Usage**: `from saq_module import SAQModule`

#### `dataset_demo.py`
- **Purpose**: Dataset và evaluation từ bài báo
- **Features**: 
  - 8 test cases từ Table 1
  - Evaluation metrics
  - Batch testing
- **Usage**: `from dataset_demo import SAQDataset`

#### `rag_pipeline.py`
- **Purpose**: Complete RAG pipeline với SAQ integration
- **Features**: 
  - SAQ → Catalog Search → Intent → Retrieval → Generation
  - Product database
  - Response generation
- **Usage**: `from rag_pipeline import RAGPipeline`

### 🌐 **Web Interface**

#### `simple_streamlit_demo.py` ⭐
- **Purpose**: Simple web interface cho demo
- **Features**: 
  - Interactive SAQ generation
  - Model selection (Rule-based, GPT-2, Qwen1.5-0.5B)
  - Hugging Face token support
  - Conversation history management
  - Dataset testing
- **Usage**: `streamlit run simple_streamlit_demo.py --server.port 8503`

### 🚀 **Demo Files**

#### `auto_demo.py` ⭐
- **Purpose**: Auto command line demo
- **Features**: 
  - Sample data demo
  - Performance comparison
  - Interactive examples
- **Usage**: `python auto_demo.py`

### 📚 **Documentation**

#### `README.md`
- Main documentation với overview, installation, usage

#### `ACCESS_DEMO.md`
- Access guide với URLs và troubleshooting

#### `HUGGINGFACE_TOKEN_GUIDE.md`
- Hướng dẫn lấy và sử dụng Hugging Face token

#### `CLEAN_PROJECT.md`
- Clean structure documentation và benefits

#### `PROJECT_STRUCTURE.md`
- This file - Detailed structure overview

#### `requirements.txt`
- Python dependencies với versions

## 🚀 **Quick Start Commands**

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

### **4. Use Core Implementation:**
```python
from core.final_saq_demo import FinalSAQ
from core.saq_module import SAQModule
from core.dataset_demo import SAQDataset
from core.rag_pipeline import RAGPipeline

# Or use __init__ exports
from core import FinalSAQ, SAQModule, SAQDataset, RAGPipeline
```

## ✅ **Clean Structure Benefits**

1. **Clear Organization**: Files được phân loại rõ ràng
2. **Easy Maintenance**: Chỉ giữ files cần thiết
3. **No Duplicates**: Loại bỏ code trùng lặp
4. **Fast Loading**: Ít files, load nhanh hơn
5. **Easy to Understand**: Structure đơn giản, dễ hiểu
6. **Git Ready**: Có .gitignore để ignore files không cần thiết

## 📋 **Files Summary**

| Category | Count | Files |
|----------|-------|-------|
| **Core Implementation** | 4 | final_saq_demo.py, saq_module.py, dataset_demo.py, rag_pipeline.py |
| **Web Interface** | 1 | simple_streamlit_demo.py |
| **Demo Files** | 1 | auto_demo.py |
| **Documentation** | 6 | README.md, ACCESS_DEMO.md, HUGGINGFACE_TOKEN_GUIDE.md, CLEAN_PROJECT.md, PROJECT_STRUCTURE.md, requirements.txt |
| **Configuration** | 1 | .gitignore |
| **Total** | **13** | All essential files |

## 🎯 **Key Files (Must Have)**

- ⭐ `final_saq_demo.py` - Main implementation
- ⭐ `simple_streamlit_demo.py` - Web interface
- ⭐ `auto_demo.py` - CLI demo
- ⭐ `requirements.txt` - Dependencies
- ⭐ `README.md` - Documentation

## 🔧 **Maintenance**

### **To Add New Feature:**
1. Add to appropriate category
2. Update this file
3. Update README.md if needed

### **To Remove File:**
1. Check if file is used
2. Update imports if needed
3. Remove from this file

---
**Clean structure giúp project dễ maintain và scale hơn!**
