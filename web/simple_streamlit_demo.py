"""
Simple Streamlit Demo cho SAQ
Version đơn giản để test
"""

import streamlit as st
import sys
import os

# Add parent directory to path để import từ core
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

try:
    from core.final_saq_demo import FinalSAQ
    from core.dataset_demo import SAQDataset
except ImportError as e:
    st.error(f"Import error: {e}")
    st.stop()

def main():
    st.set_page_config(
        page_title="SAQ Demo - Simple Version",
        page_icon="🛒",
        layout="wide"
    )
    
    st.title("🛒 SAQ Demo - Simple Version")
    st.markdown("**Standalone Query Demo dựa trên bài báo nghiên cứu**")
    
    # Initialize session state
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'saq_module' not in st.session_state:
        st.session_state.saq_module = None
    
    # Sidebar for model selection
    st.sidebar.header("⚙️ Model Configuration")
    
    # Hugging Face Token
    st.sidebar.subheader("🔑 Hugging Face Token")
    hf_token = st.sidebar.text_input(
        "Hugging Face Token (optional):", 
        type="password",
        help="Nhập token để access private models hoặc tăng rate limit"
    )
    
    if hf_token:
        st.sidebar.success("✅ Token đã được set!")
        # Set token cho environment
        import os
        os.environ["HF_TOKEN"] = hf_token
    
    model_choice = st.sidebar.selectbox(
        "Choose Model:",
        ["Rule-based only", "GPT-2 + Rule-based", "GPT-2 Medium + Rule-based", "Qwen1.5-0.5B + Rule-based"]
    )
    
    if st.sidebar.button("🔄 Load Model"):
        with st.spinner("Loading model..."):
            try:
                if model_choice == "Rule-based only":
                    st.session_state.saq_module = FinalSAQ("gpt2", use_hf=False)
                elif model_choice == "GPT-2 + Rule-based":
                    st.session_state.saq_module = FinalSAQ("gpt2", use_hf=True)
                elif model_choice == "GPT-2 Medium + Rule-based":
                    st.session_state.saq_module = FinalSAQ("gpt2-medium", use_hf=True)
                elif model_choice == "Qwen1.5-0.5B + Rule-based":
                    st.session_state.saq_module = FinalSAQ("Qwen/Qwen1.5-0.5B", use_hf=True)
                
                st.sidebar.success(f"✅ {model_choice} loaded!")
            except Exception as e:
                st.sidebar.error(f"❌ Error: {e}")
    
    # Main interface
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("💬 Conversation History")
        
        # Add conversation turn
        with st.form("add_turn"):
            st.write("**Add conversation turn:**")
            user_input = st.text_input("User Query:", placeholder="e.g., Battery size of iPhone 13?")
            bot_response = st.text_input("Bot Response:", placeholder="e.g., 3227 mAh")
            
            if st.form_submit_button("Add Turn"):
                if user_input and bot_response:
                    st.session_state.conversation_history.append({
                        "user": user_input,
                        "bot": bot_response
                    })
                    st.rerun()
        
        # Display conversation history
        if st.session_state.conversation_history:
            st.write("**Current Conversation:**")
            for i, turn in enumerate(st.session_state.conversation_history):
                st.write(f"**Turn {i+1}:**")
                st.write(f"👤 User: {turn['user']}")
                st.write(f"🤖 Bot: {turn['bot']}")
                st.write("---")
            
            if st.button("🗑️ Clear History"):
                st.session_state.conversation_history = []
                st.rerun()
        else:
            st.info("No conversation history yet. Add some turns above!")
    
    with col2:
        st.subheader("🔍 SAQ Generation")
        
        # Current query input
        current_query = st.text_input(
            "Current Query:", 
            placeholder="e.g., What about the display?",
            key="current_query"
        )
        
        # Generate SAQ button
        if st.button("🚀 Generate SAQ", type="primary"):
            if not current_query:
                st.warning("Please enter a current query!")
            elif not st.session_state.saq_module:
                st.warning("Please load a model first!")
            else:
                with st.spinner("Generating SAQ..."):
                    try:
                        result = st.session_state.saq_module.generate_saq(
                            st.session_state.conversation_history,
                            current_query
                        )
                        
                        # Display results
                        st.success("✅ SAQ Generated Successfully!")
                        
                        st.write("**Original Query:**")
                        st.code(current_query, language="text")
                        
                        st.write("**Standalone Query:**")
                        st.code(result["standalone_query"], language="text")
                        
                        st.write(f"**Method:** {result['method']}")
                        st.write(f"**Model:** {result.get('model', 'N/A')}")
                        
                        # Show conversation context
                        if result["conversation_history"]:
                            st.write("**Conversation Context:**")
                            for i, turn in enumerate(result["conversation_history"]):
                                st.write(f"Turn {i+1}: {turn['user']} → {turn['bot']}")
                                
                    except Exception as e:
                        st.error(f"Error generating SAQ: {e}")
        
        # Quick test cases
        st.subheader("🧪 Quick Test Cases")
        test_cases = [
            ("What about the display?", "Follow-up on same product"),
            ("How about iPhone 14?", "Switch to new product"),
            ("Show me cases for this phone", "Accessory search"),
            ("What's the capacity?", "Specific product query")
        ]
        
        for query, description in test_cases:
            if st.button(f"Test: {query[:30]}...", help=description):
                st.session_state.current_query = query
                st.rerun()
    
    # Dataset testing
    st.subheader("📊 Dataset Testing")
    
    if st.button("🧪 Run Dataset Test"):
        if not st.session_state.saq_module:
            st.warning("Please load a model first!")
        else:
            with st.spinner("Running dataset test..."):
                try:
                    dataset = SAQDataset()
                    test_cases = dataset.get_all_test_cases()[:5]  # First 5 cases
                    
                    results = []
                    for case in test_cases:
                        result = st.session_state.saq_module.generate_saq(
                            case['conversation_history'],
                            case['current_query']
                        )
                        results.append({
                            "case_id": case['id'],
                            "query": case['current_query'],
                            "expected": case['expected_saq'],
                            "generated": result['standalone_query'],
                            "method": result['method']
                        })
                    
                    # Display results
                    st.write("**Dataset Test Results:**")
                    for result in results:
                        with st.expander(f"Case {result['case_id']}: {result['query']}"):
                            st.write(f"**Expected:** {result['expected']}")
                            st.write(f"**Generated:** {result['generated']}")
                            st.write(f"**Method:** {result['method']}")
                            
                            # Simple success check
                            success = result['expected'].lower() in result['generated'].lower()
                            st.write(f"**Success:** {'✅' if success else '❌'}")
                    
                    # Summary
                    total_cases = len(results)
                    successful = sum(1 for r in results if r['expected'].lower() in r['generated'].lower())
                    accuracy = successful / total_cases
                    
                    st.metric("Accuracy", f"{accuracy:.1%}")
                    st.metric("Successful Cases", f"{successful}/{total_cases}")
                    
                except Exception as e:
                    st.error(f"Error running dataset test: {e}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>SAQ Demo - Contextually Aware E-Commerce QA | Based on arXiv:2508.01990v1</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
