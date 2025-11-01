# 🧹 SAQ Demo - Clean Project Structure

## ✅ **Files đã xóa (dư thừa):**
- `demo_huggingface.py` - Duplicate demo
- `improved_hf_saq.py` - Improved version không cần thiết
- `simple_hf_demo.py` - Simple demo duplicate
- `quick_demo.py` - Interactive demo duplicate
- `huggingface_saq.py` - Hugging Face module duplicate
- `streamlit_app.py` - Complex web interface duplicate
- `__pycache__/` - Python cache files

## 📁 **Files còn lại (cần thiết):**

### 🎯 **Core Files:**
- `final_saq_demo.py` - **Main SAQ implementation** với hybrid approach
- `saq_module.py` - **Original SAQ module** với OpenAI API
- `dataset_demo.py` - **Dataset và evaluation** từ bài báo
- `rag_pipeline.py` - **Complete RAG pipeline** với SAQ integration

### 🌐 **Web Interface:**
- `simple_streamlit_demo.py` - **Simple web interface** (đang chạy trên port 8503)

### 🚀 **Demo Files:**
- `auto_demo.py` - **Auto command line demo** (recommended)

### 📚 **Documentation:**
- `README.md` - **Main documentation**
- `ACCESS_DEMO.md` - **Access guide**
- `HUGGINGFACE_TOKEN_GUIDE.md` - **Hugging Face token guide**
- `CLEAN_PROJECT.md` - **This file**
- `requirements.txt` - **Dependencies**
- `.gitignore` - **Git ignore file**

## 🎯 **Cách sử dụng sau khi clean:**

### **1. Web Interface:**
```bash
streamlit run simple_streamlit_demo.py --server.port 8503
```
- URL: http://localhost:8503

### **2. Command Line Demo:**
```bash
python auto_demo.py
```

### **3. Core Implementation:**
```python
from final_saq_demo import FinalSAQ
from saq_module import SAQModule
from dataset_demo import SAQDataset
```

## 📊 **Project Structure:**

```
SAQ Demo/
├── 🎯 Core Implementation
│   ├── final_saq_demo.py      # Main SAQ với hybrid approach
│   ├── saq_module.py          # Original SAQ module
│   ├── dataset_demo.py        # Dataset và evaluation
│   └── rag_pipeline.py        # Complete RAG pipeline
├── 🌐 Web Interface
│   └── simple_streamlit_demo.py # Simple web interface
├── 🚀 Demo Files
│   └── auto_demo.py           # Auto command line demo
└── 📚 Documentation
    ├── README.md              # Main documentation
    ├── ACCESS_DEMO.md         # Access guide
    ├── CLEAN_PROJECT.md       # This file
    └── requirements.txt       # Dependencies
```

## ✅ **Benefits của clean structure:**

1. **Dễ maintain**: Chỉ giữ lại files cần thiết
2. **Clear structure**: Mỗi file có mục đích rõ ràng
3. **No duplicates**: Loại bỏ code trùng lặp
4. **Better performance**: Ít files hơn, load nhanh hơn
5. **Easy to understand**: Structure đơn giản, dễ hiểu

## 🚀 **Quick Start:**

### **Web Demo:**
```bash
streamlit run simple_streamlit_demo.py --server.port 8503
# Truy cập: http://localhost:8503
```

### **CLI Demo:**
```bash
python auto_demo.py
```

### **Core Usage:**
```python
# Hybrid approach (recommended)
saq = FinalSAQ("gpt2", use_hf=True)
result = saq.generate_saq(history, query)

# Original approach
saq = SAQModule(api_key="your-key")
result = saq.generate_saq(history, query)
```

---
**Clean project structure giúp demo chạy nhanh hơn và dễ maintain hơn!**
