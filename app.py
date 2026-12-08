import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="C语言助教智能体", page_icon="💻", layout="centered")

st.title("💻 C语言初学者代码诊断助教")
st.caption("具备自我迭代诊断、支持多轮连续追问与内存/流程图解的大一C语言助教智能体")

with st.sidebar:
    st.header("🔑 密钥与控制台")
    user_api_key = st.text_input(
        "请输入你的阿里云百炼 API Key：",
        type="password",
        placeholder="sk-xxxxxxxxxxxxxxxxxxxxxxxx"
    )
    st.caption("密钥仅在当前浏览器会话中使用，不会被保存或上传。")

    st.divider()
    st.header("⚙️ 代码诊断区")
    input_code = st.text_area(
        "C 语言代码：",
        height=200,
        placeholder='#include <stdio.h>\n\nint main() {\n    int a;\n    scanf("%d", a);\n    return 0;\n}'
    )
    start_diagnose = st.button("🚀 开始双重迭代诊断", type="primary")
    if st.button("🗑️ 清空当前对话历史"):
        st.session_state.messages = []
        st.rerun()

if not user_api_key.strip():
    st.info("👈 请先在左侧边栏输入你的 API Key，然后再开始诊断和追问。")
    st.stop()

client = OpenAI(
    api_key=user_api_key.strip(),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

def run_reflection_agent(user_c_code):
    step1_prompt = (
        "你是一名大一C语言助教。请指出学生代码里的具体错因、修改方案，并给出通俗解释。"
    )
    first_draft = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": step1_prompt},
            {"role": "user", "content": f"请诊断以下C语言代码：\n```c\n{user_c_code}\n```"}
        ]
    ).choices[0].message.content

    step2_prompt = (
        "你是一名严谨的C语言教学督导与架构师。请审查上一位助教写出的诊断草稿：\n"
        "1. 纠错核验：检查指出的错因是否百分之百准确（严防大模型幻觉，如指针、格式占位符是否说错）；\n"
        "2. 语言润色：确保用语通俗生动，禁止使用初学者难以理解的偏僻黑话，附上一句好记的顺口溜；\n"
        "3. 可视化图解：如果涉及指针指向、内存分布或控制流循环，请务必用一段标准的 ```mermaid 流程图语法将其直观呈现出来；若不涉及则画出程序逻辑流。\n\n"
        "请直接输出迭代完善后的最终教学报告。"
    )
    refined_output = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": step2_prompt},
            {"role": "user", "content": f"【学生代码】：\n{user_c_code}\n\n【初版诊断】：\n{first_draft}"}
        ]
    ).choices[0].message.content

    return refined_output

if start_diagnose:
    if not input_code.strip():
        st.sidebar.warning("⚠️ 请先输入 C 语言代码！")
    else:
        user_prompt = f"请帮我诊断这段 C 语言代码：\n```c\n{input_code}\n```"
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("🤖 智能体正在执行两阶段自我迭代与图表生成..."):
                try:
                    final_reply = run_reflection_agent(input_code)
                    st.markdown(final_reply)
                    st.session_state.messages.append({"role": "assistant", "content": final_reply})
                except Exception as e:
                    st.error(f"调用失败，请检查 Key 是否正确或网络是否正常：{e}")

if follow_up := st.chat_input("针对刚才的诊断结果，有什么不懂的地方可以继续追问助教..."):
    st.session_state.messages.append({"role": "user", "content": follow_up})
    with st.chat_message("user"):
        st.markdown(follow_up)

    with st.chat_message("assistant"):
        with st.spinner("助教正在思考你的追问..."):
            chat_context = [
                {"role": "system", "content": "你是耐心的C语言助教，结合上下文和之前的代码诊断，回答学生的深入追问。如有必要可附上 mermaid 图表。"}
            ]
            for m in st.session_state.messages:
                chat_context.append({"role": m["role"], "content": m["content"]})

            try:
                follow_up_reply = client.chat.completions.create(
                    model="qwen-plus",
                    messages=chat_context
                ).choices[0].message.content
                st.markdown(follow_up_reply)
                st.session_state.messages.append({"role": "assistant", "content": follow_up_reply})
            except Exception as e:
                st.error(f"追问失败，请检查 Key 或网络：{e}")
