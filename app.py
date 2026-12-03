from logging import PlaceHolder
import math
import os
import re

import numpy as np
import streamlit as st
from matplotlib.figure import Figure

# =====================================================================
# 중3 수학 <제곱근의 뜻과 성질> 인터랙티브 학습 앱
# 실행: streamlit run app.py
# =====================================================================

st.set_page_config(page_title="대체 그놈의 루트는 뭐길래?", page_icon="🧮")

st.title("대체 그놈의 '*루트*'는 뭐길래?")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["복습", "제곱근이란?", "제곱근의 뜻", "제곱근의 성질", "연습문제"]
)

# 탭별 입장 암호
CODE_2 = "0128"   # 탭 1 -> 탭 2
CODE_3 = "20"     # 탭 2 -> 탭 3  (피타고라스 5글자 x 히파소스 4글자)
CODE_4 = "12"     # 탭 3 -> 탭 4  (144의 양의 제곱근)


# ---------------------------------------------------------------------
# 공통 도우미 함수
# ---------------------------------------------------------------------
def gate(n, code, label, empty_msg, wrong_msg, welcome_msg):
    """암호를 맞히면 session_state에 잠금 해제 상태를 저장하고 True를 반환."""
    key = "unlocked_" + str(n)
    if key not in st.session_state:
        st.session_state[key] = False

    if st.session_state[key]:
        st.caption("🔓 잠금이 해제된 탭입니다.")
        return True

    entered = st.text_input(label, key="code_input_" + str(n))
    entered = entered.strip()
    if entered == "":
        st.warning(empty_msg)
        return False
    if entered == code:
        st.session_state[key] = True
        st.success(welcome_msg)
        st.divider()
        return True
    st.error(wrong_msg)
    return False


def mc_form(key, question, options, correct, ok_msg, wrong_msg,
            hints=None, pre=None, balloons=True):
    """객관식 한 문항짜리 st.form (제출 버튼 포함)."""
    with st.form(key):
        if pre is not None:
            pre()
        choice = st.radio(question, options, index=None, key=key + "_radio")
        submitted = st.form_submit_button("제출")

    if submitted:
        if choice is None:
            st.warning("답을 선택한 후 제출 버튼을 눌러주세요.")
        else:
            idx = options.index(choice)
            if idx == correct:
                st.success(ok_msg)
                if balloons:
                    st.balloons()
            else:
                msg = wrong_msg
                if hints is not None and hints[idx]:
                    msg = hints[idx]
                st.error(msg)


def show_triangle(path, base, height, hyp, width=200):
    """이미지 파일이 있으면 보여주고, 없으면 직각삼각형을 직접 그린다."""
    try:
        if os.path.exists(path):
            st.image(path, width=width)
            return
    except Exception:
        pass

    fig = Figure(figsize=(3.2, 2.4))
    ax = fig.subplots()
    ax.plot([0, 4, 0, 0], [0, 0, 3, 0], color="#333333", lw=2)
    ax.plot([0.35, 0.35, 0], [0, 0.35, 0.35], color="#333333", lw=1)
    ax.text(2.0, -0.4, base, ha="center", va="center", fontsize=14)
    ax.text(-0.35, 1.5, height, ha="center", va="center", fontsize=14)
    ax.text(2.35, 1.75, hyp, ha="left", va="center", fontsize=14)
    ax.set_xlim(-1.0, 4.8)
    ax.set_ylim(-0.9, 3.5)
    ax.set_aspect("equal")
    ax.axis("off")
    left, _ = st.columns([1, 1])
    with left:
        st.pyplot(fig)


def sqrt2_figure(theta):
    """한 변이 1인 정사각형의 대각선을 수직선 위로 돌려 내리는 그림."""
    r = math.sqrt(2)
    fig = Figure(figsize=(7, 3.4))
    ax = fig.subplots()

    # 수직선
    ax.plot([-0.4, 3.2], [0, 0], color="#444444", lw=1.5)
    for t in range(4):
        ax.plot([t, t], [-0.06, 0.06], color="#444444", lw=1.5)
        ax.text(t, -0.27, str(t), ha="center", va="center", fontsize=11)

    # 정사각형
    ax.fill([0, 1, 1, 0], [0, 0, 1, 1], color="#cfe8ff", alpha=0.8)
    ax.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], color="#2b6cb0", lw=2)
    ax.plot([0, 1], [0, 1], color="#2b6cb0", ls="--", lw=1)
    ax.text(0.5, 1.1, "1", ha="center", va="center", fontsize=11, color="#2b6cb0")
    ax.text(-0.1, 0.5, "1", ha="right", va="center", fontsize=11, color="#2b6cb0")

    # 대각선이 지나온 호
    ang = np.radians(np.linspace(theta, 45, 60))
    ax.plot(r * np.cos(ang), r * np.sin(ang), ls=":", color="#999999", lw=1.5)

    # 돌아가는 대각선
    t = math.radians(theta)
    px, py = r * math.cos(t), r * math.sin(t)
    ax.plot([0, px], [0, py], color="#d9480f", lw=3)
    ax.plot([px], [py], "o", color="#d9480f", markersize=8)
    ax.text(px / 2 - 0.16 * math.sin(t), py / 2 + 0.16 * math.cos(t),
            r"$\sqrt{2}$", ha="center", va="center", fontsize=13, color="#d9480f")

    if theta == 0:
        ax.annotate(r"$\sqrt{2}\approx 1.414\ldots$", xy=(r, 0), xytext=(r + 0.15, 0.75),
                    fontsize=13, color="#d9480f", ha="left",
                    arrowprops=dict(arrowstyle="->", color="#d9480f"))

    ax.set_xlim(-0.5, 3.3)
    ax.set_ylim(-0.6, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


def fmt(v):
    return "{:g}".format(v)


# =====================================================================
# 탭 1 : 복습
# =====================================================================
with tab1:
    st.subheader("📐 피타고라스 정리 복습")
    st.markdown(
        r"직각삼각형에서 직각을 낀 두 변의 길이를 $a,\ b$, 빗변의 길이를 $c$라 하면 "
        r"$\enspace a^2+b^2=c^2$ 이 성립합니다."
    )

    mc_form(
        "form_a1",
        r"**복습문제(1)**. 밑변이 $\enspace 3$이고 높이가 $\enspace 4$인 직각삼각형의 빗변의 길이는?",
        [r"$1$", r"$3$", r"$5$", r"$7$", r"$9$"],
        2,
        r"🎉 정답입니다! $3^2+4^2=25$니까, 빗변의 길이는 $5$가 되어야겠죠!",
        "❌ 다시 생각해보세요. $3^2+4^2$을 먼저 계산해 볼까요?",
        pre=lambda: show_triangle("p2.png", "3", "4", "x", width=200),
    )

    mc_form(
        "form_a2",
        r"**복습문제(2)**. 빗변이 $\enspace 13$이고 높이가 $\enspace 5$인 직각삼각형의 밑변의 길이는?",
        [r"$10$", r"$11$", r"$12$", r"$13$", r"$14$"],
        2,
        r"🎉 정답입니다! $x^2+5^2=13^2$니까, $x^2=169-25=144$이므로, 밑변의 길이는 $12$가 되어야겠죠!",
        "❌ 다시 생각해보세요. $x^2+5^2=13^2$에서 $x^2$의 값을 먼저 구해 보세요.",
        pre=lambda: show_triangle("p1.png", "x", "5", "13", width=400),
    )

    if "a_hint" not in st.session_state:
        st.session_state["a_hint"] = False

    with st.form("form_a3"):
        st.markdown("**Q.**  **피타고라스 정리**를 사용하면 모든 직각삼각형의 변의 길이를 알 수 있을까?")
        yes_btn = st.form_submit_button("YES")
        no_btn = st.form_submit_button("NO")

    if yes_btn or no_btn:
        st.session_state["a_hint"] = True

    if st.session_state["a_hint"]:
        st.warning(
            "흠...한 번 당사자인 피타고라스에게 직접 물어봅시다. "
            r"(다음 탭 입장 코드 : $0128$)"
        )

# =====================================================================
# 탭 2 : 제곱근이란?
# =====================================================================
with tab2:
    if gate(
        2, CODE_2,
        "클래스 코드를 입력하세요",
        "첫 번째 탭(복습)에서 얻은 코드를 입력하시오.",
        "코드가 일치하지 않습니다.",
        "환영합니다! 기원전 5세기 그리스로 이동했습니다.",
    ):
        if "t2_step" not in st.session_state:
            st.session_state["t2_step"] = 0

        step = st.session_state["t2_step"]

        # [0단계] 히파소스의 첫 질문
        if step == 0:
            st.write("기원전 570년경... 피타고라스에게 그의 제자 **'히파소스'**가 찾아와 질문한다.")
            if st.button("🗣️ 히파소스: 스승님, 이 문제를 보셨습니까?"):
                st.session_state["t2_step"] = 1
                st.rerun()

        # [1단계] 문제 제시
        if step >= 1:
            if os.path.exists("p3.png"):
                try:
                    st.image("p3.png", width=250)
                except Exception:
                    pass
            st.info(r"**문제**: 한 변의 길이가 $1$인 정사각형의 대각선의 길이 $x$는 얼마일까?")
            st.chat_message("user", avatar="🧑‍🎓").write(
                r"**히파소스**: 스승님의 정리에 따르면 $1^2 + 1^2 = x^2$, 즉 **$x^2 = 2$**가 됩니다. "
                r"이 길이 $x$를 분수로 나타내 주십시오!"
            )
            st.chat_message("assistant", avatar="🧔").write(
                r"**피타고라스**: 허허, 세상의 모든 수는 분수로 나타낼 수 있는 법! "
                r"내가 직접 제곱해서 $2$가 되는 수를 계산해 주마!"
            )
            if step == 1:
                if st.button("✍️ 피타고라스의 계산 들여다보기"):
                    st.session_state["t2_step"] = 2
                    st.rerun()

        # [2단계] 피타고라스의 계산 체험
        if step >= 2:
            st.divider()
            st.subheader(r"📜 피타고라스의 양피지: 제곱해서 $2$가 되는 수 찾기")
            st.write(r"피타고라스가 숫자를 키워가며 $x^2 = 2$가 되는 값을 찾고 있습니다. 직접 조절하며 피타고라스를 도와보세요!")

            guess = st.number_input(
                "피타고라스가 대입해 본 숫자 x (예: 1.4, 1.41, 1.414...)",
                min_value=1.0, max_value=2.0, value=1.4, step=0.001, format="%.4f",
                key="t2_guess",
            )
            st.write("대입한 수: **" + "{:.4f}".format(guess) + "**")
            st.write(r"👉 제곱한 결과($x^2$): **" + "{:.6f}".format(guess ** 2) + "**")

            if abs(guess ** 2 - 2) < 0.0001:
                st.warning(r"땀을 뻘뻘 흘리는 피타고라스... 아무리 소수점 아래를 계산해도 딱 $2$가 나오지 않습니다!")

            if "t2_reflection" not in st.session_state:
                st.session_state["t2_reflection"] = ""

            with st.form("form_t2_reflection"):
                reflection_input = st.text_area(
                    r"✍️ 숫자를 움직여 보며 관찰한 결과와 든 생각을 자유롭게 적어보세요.",
                    value=st.session_state["t2_reflection"],
                    placeholder="",
                    height=100,
                )
                reflection_submit = st.form_submit_button("생각 기록하기")

            if reflection_submit:
                if reflection_input.strip() == "":
                    st.warning("생각을 입력한 뒤 기록 버튼을 눌러주세요!")
                else:
                    st.session_state["t2_reflection"] = reflection_input.strip()

            if st.session_state["t2_reflection"]:
                st.success("📝 기록된 내 생각: " + st.session_state["t2_reflection"])

            if step == 2:
                if st.button("😨 피타고라스의 반응은?"):
                    st.session_state["t2_step"] = 3
                    st.rerun()

        # [3단계] 좌절, 나레이션, 근호 기호의 탄생
        if step >= 3:
            st.divider()
            st.chat_message("assistant", avatar="🧔").write(
                r"**피타고라스**: 이럴 수가… 제곱해서 $2$가 되는 분수는 존재하지 않는단 말인가! "
                r"내 완벽한 수의 세계가 무너지고 있어…!"
            )
            st.chat_message("user", avatar="🧑‍🎓").write(
                "**히파소스**: 스승님, 분수로 나타낼 수 없는 새로운 수가 존재하는 것입니다! 세상에 이 사실을—"
            )

            st.error(
                "*피타고라스는 우주의 모든 수를 분수로 나타낼 수 있을 거라고 믿었지만,*  \n"
                "*겨우 정사각형의 대각선 하나를 구하지 못한다는 사실에 극심한 수치를 느끼고*  \n"
                "*결국 이 비밀을 발설하려던 제자 히파소스를 깊은 바다에 빠뜨려 죽이고 말았다.*"
            )

            st.success(r"### 💡 새로운 기호 '루트($\sqrt{\phantom{x}}$)'의 탄생!")
            st.markdown(
                r"""
피타고라스조차 분수로 적을 수 없었던 **$1.41421356\dots$** 처럼 끝없이 이어지는 수!
이 수를 매번 다 적을 수 없기에, 후대의 수학자들은 **제곱해서 $2$가 되는 양수**를 간단히 나타내기 위해
**근호**($\sqrt{\phantom{x}}$)라는 새로운 기호를 약속했습니다.
"""
            )

            if step == 3:
                if st.button("🧑‍🏫 선생님의 설명 듣기: 루트는 정말 '수'일까?"):
                    st.session_state["t2_step"] = 4
                    st.rerun()

        # [4단계] 인식론적 장애 2 해결 : 루트는 기호가 아니라 '수'이다
        if step >= 4:
            st.divider()
            st.subheader(r"📏 $\sqrt{2}$는 수직선 위에 찍히는 '수'")
            st.write(
                "아래 슬라이더를 움직여 정사각형의 대각선을 **수직선 위로 돌려 내려 보세요.** "
                "대각선의 끝점이 수직선 위 어디에 놓이게 될까요?"
            )

            theta = st.slider(
                "대각선을 돌려 내리기 (45°에서 0°까지)",
                min_value=0, max_value=45, value=45, step=1, format="%d°",
                key="t2_theta",
            )
            st.pyplot(sqrt2_figure(theta))

            if theta == 0:
                st.success(r"🎯 대각선의 끝점이 수직선 위 $1.414\dots$ 지점에 정확히 찍혔습니다! 이 점이 바로 $\sqrt{2}$입니다.")
            else:
                st.caption("슬라이더를 0°까지 내려 보세요.")

            st.chat_message("assistant", avatar="🧑‍🏫").markdown(
                r"""
즉, $\sqrt{\phantom{x}}$는 단순히 $+$나 $-$같은 연산 기호가 아니라, **실제 수**를 뜻하는 기호다.
"""
            )

            # 탭 2 간략 확인문제
            st.divider()
            st.subheader("✍️ 탭 2 확인문제")
            mc_form(
                "form_b_check",
                r"**확인 문제**. $\sqrt{2}$에 대한 설명으로 옳은 것은?",
                [
                    r"$\sqrt{2}$는 문자와 같은 기호라서 크기가 없다.",
                    r"$\sqrt{2}$는 수직선 위 $1$과 $2$ 사이에 정확히 놓이는 수이다.",
                    r"$\sqrt{2}$는 분수로 정확히 나타낼 수 있다.",
                    r"$\sqrt{2}$는 $1.4$와 정확히 같다.",
                ],
                1,
                r"🎉 정답입니다! $\sqrt{2}$는 수직선 위에 정확한 위치가 있는 '수'이고, $1<\sqrt{2}<2$ 입니다.",
                "❌ 다시 생각해보세요. 슬라이더로 확인한 점의 위치를 떠올려 보세요.",
                hints=[
                    r"❌ $\sqrt{2}$는 기호처럼 보이지만 수직선 위에 점으로 찍히는 '수'예요.",
                    None,
                    r"❌ 피타고라스도 $\sqrt{2}$를 분수로 나타내지 못했죠? 분수로는 나타낼 수 없어요.",
                    r"❌ $1.4^2=1.96$이라서 $2$가 아니에요. $\sqrt{2}$는 $1.4$보다 조금 더 큰 수예요.",
                ],
            )

            st.info(
                r"🔑 **다음 탭 암호 힌트** : '**피타고라스**'의 글자 수 $\times$ '**히파소스**'의 글자 수 $=$ ?"
            )

            if st.button("🔄 대화 처음부터 다시 보기"):
                st.session_state["t2_step"] = 0
                st.rerun()

# =====================================================================
# 탭 3 : 제곱근의 뜻
# =====================================================================
with tab3:
    if gate(
        3, CODE_3,
        "두 번째 탭에서 얻은 암호를 입력하세요",
        "두 번째 탭(제곱근이란?) 마지막에 나온 암호를 입력하시오.",
        "암호가 일치하지 않습니다. 두 인물의 이름 글자 수를 다시 세어보세요!",
        "정답입니다! (피타고라스 5글자 × 히파소스 4글자 = 20) 제곱근의 수학적 의미를 알아봅시다.",
    ):
        # ---- 1. 정의 ----
        st.subheader(r"📘 1. '$a$의 제곱근'이란 무엇일까?")
        st.info(
            r"""
일반적으로 **$a$의 제곱근**의 수학적인 의미는
$$x^2 = a$$
를 만족하는 **모든 $x$**를 말합니다. (즉, 제곱해서 $a$가 되는 수!)
"""
        )

        # ---- 2. 학생 선행 추론 ----
        st.subheader(r"🤔 2. 직접 생각해 보기: $9$의 제곱근은 무엇일까?")
        st.write("방금 배운 뜻에 따라, 제곱해서 9가 되는 수를 아래 칸에 자유롭게 적어보세요!")

        if "c_answered" not in st.session_state:
            st.session_state["c_answered"] = False
        if "c_user_input" not in st.session_state:
            st.session_state["c_user_input"] = ""
        if "c_wrong_msg" not in st.session_state:
            st.session_state["c_wrong_msg"] = ""

        with st.form("form_c_guess"):
            user_ans = st.text_input("내가 생각한 9의 제곱근:", placeholder="숫자를 입력하세요")
            guess_submit = st.form_submit_button("답 확인하기")

        if guess_submit:
            raw = user_ans.strip()
            if raw == "":
                st.warning("답을 먼저 입력한 뒤 확인 버튼을 눌러주세요!")
            else:
                norm = raw.replace(" ", "").replace("−", "-").replace("－", "-")
                has_neg = ("-3" in norm) or ("±3" in norm) or ("+-3" in norm)
                has_pos = ("±3" in norm) or (re.search(r"(?<!-)3(?![\d.])", norm) is not None)
                nums = re.findall(r"[+-]?\d+(?:\.\d+)?", norm)

                if (has_pos or has_neg) and all(abs(float(n)) == 3.0 for n in nums):
                    st.session_state["c_answered"] = True
                    st.session_state["c_user_input"] = raw
                    st.session_state["c_wrong_msg"] = ""
                else:
                    st.session_state["c_answered"] = False
                    if nums:
                        checks = []
                        for n in nums:
                            v = float(n)
                            if abs(v) != 3.0:
                                checks.append(
                                    r"$(" + fmt(v) + r")^2 = " + fmt(v * v) + r" \neq 9$"
                                )
                        calc_str = ", ".join(checks) if checks else ""
                        st.session_state["c_wrong_msg"] = (
                            f"❌ 틀렸습니다! 입력한 값을 직접 제곱해 보면 {calc_str} 이므로 $9$가 나오지 않습니다. "
                            "제곱해서 $9$가 되는 수를 다시 입력해 보세요!"
                        )
                    else:
                        st.session_state["c_wrong_msg"] = (
                            "❌ 숫자로 다시 입력해 주세요! 제곱해서 $9$가 되는 수를 생각해 봅시다."
                        )

        if st.session_state["c_wrong_msg"]:
            st.error(st.session_state["c_wrong_msg"])

        if st.session_state["c_answered"]:
            ans = st.session_state["c_user_input"]
            norm = ans.replace(" ", "").replace("−", "-").replace("－", "-")
            has_neg = ("-3" in norm) or ("±3" in norm) or ("+-3" in norm)
            has_pos = ("±3" in norm) or (re.search(r"(?<!-)3", norm) is not None)

            st.write("👉 내가 적은 답: **" + ans + "**")

            if has_pos and has_neg:
                st.success(r"👏 와, 대단합니다! 양수 $3$뿐만 아니라 음수 $-3$까지 정확하게 찾아냈군요!")
            elif has_pos:
                st.warning(
                    r"💡 맞아요, $3^2 = 9$이니까 $3$은 확실히 $9$의 제곱근입니다! "
                    r"대부분의 친구들이 여기서 멈춰요. **그런데... 혹시 하나가 더 있지 않을까요?**"
                )
            elif has_neg:
                st.warning(
                    r"💡 $(-3)^2 = 9$이니까 **$-3$**도 $9$의 제곱근이 맞아요! "
                    r"**그런데... 혹시 하나가 더 있지 않을까요?**"
                )

            st.divider()

            # ---- 3. 양의 제곱근 · 음의 제곱근 ----
            st.subheader("🔍 3. 양의 제곱근과 음의 제곱근")
            st.markdown(
                r"""
우리는 $3^2 = 9$라는 사실을 통해 $9$의 제곱근 중 하나가 $3$이라는 것을 쉽게 알 수 있습니다.
그러나 동시에 음수를 제곱한 식인 $(-3)^2 = 9$도 성립합니다!

따라서 양수의 제곱근은 언제나 **절댓값은 같지만 부호만 다른 두 개의 수**로 나옵니다.
"""
            )

            col1, col2, col3 = st.columns(3)
            with col1:
                st.error("◀ **음의 제곱근**\n\n$-3$ ( $ = -\\sqrt{9}$)")
            with col2:
                st.markdown(
                    "<div style='text-align: center; padding-top: 15px;'>"
                    "<b>기준점: 0</b><br>⬅️ 절댓값 같음 ➡️</div>",
                    unsafe_allow_html=True,
                )
            with col3:
                st.info("▶ **양의 제곱근**\n\n$+3$ ( $=\\sqrt{9}$)")

            st.markdown(
                r"""
이처럼 $0$을 기준으로 오른쪽의 양수를 **양의 제곱근**, 왼쪽의 음수를 **음의 제곱근**이라고 부르며,
두 수를 한꺼번에 묶어서 **$\pm 3$** (읽기: 플러스 마이너스 3)으로 간단히 나타냅니다.

- $a$의 **양의 제곱근**을 $\sqrt{a}$ (루트 $a$)로 나타냅니다. → $\sqrt{9}=3$
- $a$의 **음의 제곱근**을 $-\sqrt{a}$ (마이너스 루트 $a$)로 나타냅니다. → $-\sqrt{9}=-3$
- $0$의 제곱근은 $0$ 하나뿐입니다.
"""
            )

            st.divider()

            # ---- 4. 인식론적 장애 3 : 음수의 제곱근은 존재하지 않는다 ----
            st.subheader(r"🚫 4. 그럼 $-4$의 제곱근은 무엇일까?")
            st.markdown(
                r"""
$-4$의 제곱근이 있다면, 제곱해서 $-4$가 되는 수 $x$ ($x^2=-4$)가 있어야 합니다.
그런데 **'제곱한다'는 것은 결국 '같은 수'를 두 번 곱한다는 뜻**이었죠?
우리가 이미 배운 **정수와 유리수의 곱셈 규칙**으로 확인해 봅시다.
"""
            )

            cc1, cc2, cc3 = st.columns(3)
            with cc1:
                st.info(
                    r"**양수를 두 번 곱하면**" "\n\n"
                    r"$(+)\times(+)=(+)$" "\n\n"
                    r"예) $3\times3=9$"
                )
            with cc2:
                st.info(
                    r"**$0$을 두 번 곱하면**" "\n\n"
                    r"$0\times0=0$" "\n\n"
                    r"예) $0^2=0$"
                )
            with cc3:
                st.info(
                    r"**음수를 두 번 곱하면**" "\n\n"
                    r"$(-)\times(-)=(+)$" "\n\n"
                    r"예) $(-3)\times(-3)=9$"
                )

            st.write("직접 어떤 수를 골라 제곱해 보면서 확인해 보세요!")
            x_val = st.number_input(
                "제곱해 볼 수 x",
                min_value=-10.0, max_value=10.0, value=-3.0, step=0.5,
                key="t3_x",
            )
            xs = fmt(x_val)
            sq = fmt(x_val * x_val)
            if x_val > 0:
                case_txt = r"양수 × 양수 = **양수**"
            elif x_val == 0:
                case_txt = r"0 × 0 = **0**"
            else:
                case_txt = r"음수 × 음수 = **양수**"
            st.markdown(
                "$(" + xs + ")^2=(" + xs + r")\times(" + xs + ")=" + sq + "$ → " + case_txt
            )

            st.success(
                r"""
✅ **결론**
어떤 수를 제곱한 결과는 **언제나 $0$ 이상($0$ 또는 양수)**입니다.
따라서 제곱해서 **음수**가 되는 수는 존재할 수 없습니다.
즉, **음수의 제곱근은 존재하지 않습니다!**
"""
            )

            st.markdown(
                r"""
| 제곱근을 구하려는 수 | 제곱근의 개수 | 예 |
|:---:|:---:|:---:|
| 양수 | $2$개 (양의 제곱근, 음의 제곱근) | $9$의 제곱근 $\Rightarrow \pm 3$ |
| $0$ | $1$개 | $0$의 제곱근 $\Rightarrow 0$ |
| 음수 | $0$개 (존재하지 않음) | $-4$의 제곱근 $\Rightarrow$ 없음 |
"""
            )

            st.divider()

            # ---- 5. 인식론적 장애 4 : 음의 제곱근 vs 음수의 제곱근 ----
            st.subheader("⚖️ 5. 용어 구분 코너: '음의 제곱근' vs '음수의 제곱근'")
            st.markdown(
                r"""
- **음의 제곱근**: 어떤 $0$ 이상인 수 $a$의 제곱근이 존재할 때, 그 부호가 음수인 제곱근을 뜻함
  - 예) $4$의 음의 제곱근은 $-2$이다.
- **음수의 제곱근**: 어떤 $0$보다 작은 음수 $a$의 제곱근을 뜻함. 실제로 존재하지 않음.
  - 예) $-4$의 제곱근은 존재하지 않는다.
"""
            )

            st.divider()

            # ---- 6. 탭 3 확인문제 ----
            st.subheader("✍️ 탭 3 확인문제")
            mc_form(
                "form_c_check",
                r"**확인 문제**. 제곱근에 대한 설명으로 옳은 것은?",
                [
                    r"$9$의 제곱근은 $3$ 하나뿐이다.",
                    r"$9$의 제곱근은 $\pm 3$이다.",
                    r"$-9$의 제곱근은 $\pm 3$이다.",
                    r"$0$의 제곱근은 존재하지 않는다.",
                ],
                1,
                r"🎉 정확합니다! 양수 $9$의 제곱근은 $3$과 $-3$, 즉 $\pm 3$입니다.",
                "❌ 다시 생각해보세요.",
                hints=[
                    r"❌ $(-3)^2=9$도 성립하므로 $-3$도 $9$의 제곱근입니다.",
                    None,
                    r"❌ $-9$는 음수이므로 제곱근이 존재하지 않습니다.",
                    r"❌ $0^2=0$이므로 $0$의 제곱근은 $0$ 하나가 존재합니다.",
                ],
            )

            st.info(r"🔑 **다음 탭 암호 힌트** : $144$의 **양의 제곱근**은 무엇일까요? (그 값이 암호입니다)")

# =====================================================================
# 탭 4 : 제곱근의 성질
# =====================================================================
with tab4:
    if gate(
        4, CODE_4,
        "세 번째 탭에서 얻은 암호를 입력하세요",
        "세 번째 탭(제곱근의 뜻) 마지막에 나온 암호를 입력하시오.",
        "암호가 일치하지 않습니다. 힌트를 다시 읽어 보세요!",
        "정답입니다! 제곱근의 성질을 알아봅시다.",
    ):
        st.subheader(r"🧪 제곱과 근호의 성질 ($a>0$일 때)")
        st.markdown(
            r"""
$a>0$일 때, 다음 네 가지 성질이 성립합니다.

| 성질 | 읽는 법 | 의미 |
|:---:|:---|:---|
| $(\sqrt{a})^2=a$ | 루트 $a$의 제곱 | $a$의 양의 제곱근을 제곱하면 $a$ |
| $(-\sqrt{a})^2=a$ | 마이너스 루트 $a$의 제곱 | $a$의 음의 제곱근을 제곱해도 $a$ |
| $\sqrt{a^2}=a$ | 루트 $a$ 제곱 | $a^2$의 양의 제곱근은 $a$ |
| $\sqrt{(-a)^2}=a$ | 루트 $(-a)$ 제곱 | $(-a)^2=a^2$이므로 결과는 $a$ |
"""
        )

        st.divider()
        st.subheader("🔬 성질 체험 계산기")
        st.write("식과 $a$의 값을 고른 뒤, 슬라이더를 움직여 풀이 과정을 단계별로 확인해 보세요.")

        kind_labels = [
            r"$(\sqrt{a})^2$",
            r"$(-\sqrt{a})^2$",
            r"$\sqrt{a^2}$",
            r"$\sqrt{(-a)^2}$",
        ]
        kind_label = st.radio("식 고르기", kind_labels, horizontal=True, key="t4_kind")
        kind = kind_labels.index(kind_label)

        a_val = st.number_input(
            "a의 값 (양의 정수)", min_value=1, max_value=99, value=5, step=1, key="t4_a"
        )
        A = str(a_val)
        B = str(a_val * a_val)

        if kind == 0:
            steps = [
                ("식 쓰기", r"(\sqrt{" + A + r"})^2",
                 r"$\sqrt{" + A + r"}$는 **제곱해서 $" + A + r"$가 되는 양수**입니다."),
                ("제곱의 뜻 이용", r"(\sqrt{" + A + r"})^2=\sqrt{" + A + r"}\times\sqrt{" + A + "}",
                 "같은 수를 두 번 곱한 것이니, 제곱해서 " + A + "가 되도록 약속한 그 수를 다시 제곱한 셈입니다."),
                ("결과", r"(\sqrt{" + A + r"})^2=" + A,
                 r"제곱근의 뜻에 따라 제곱해서 $" + A + r"$가 되는 수를 제곱하였으므로 결과는 $" + A + r"$입니다."),
            ]
            val = math.sqrt(a_val) ** 2
        elif kind == 1:
            steps = [
                ("식 쓰기", r"(-\sqrt{" + A + r"})^2",
                 r"$-\sqrt{" + A + r"}$는 " + A + "의 **음의 제곱근**입니다."),
                ("음수를 두 번 곱하기",
                 r"(-\sqrt{" + A + r"})\times(-\sqrt{" + A + r"})=(+)\sqrt{" + A + r"}\times\sqrt{" + A + "}",
                 "(음수) × (음수) = (양수) 이므로 부호가 사라집니다."),
                ("결과", r"(-\sqrt{" + A + r"})^2=" + A,
                 r"제곱근의 뜻에 따라 $" + A + r"$의 음의 제곱근을 제곱하였으므로 결과는 $" + A + r"$입니다."),
            ]
            val = (-math.sqrt(a_val)) ** 2
        elif kind == 2:
            steps = [
                ("식 쓰기", r"\sqrt{" + A + r"^2}",
                 "먼저 근호 안의 " + A + "²을 계산합니다."),
                ("근호 안 계산", r"\sqrt{" + A + r"^2}=\sqrt{" + B + "}",
                 r"$\sqrt{" + B + r"}$는 **제곱해서 $" + B + r"$가 되는 양수**입니다."),
                ("결과", r"\sqrt{" + A + r"^2}=" + A,
                 r"제곱근의 뜻에 따라 $" + B + r"$의 양의 제곱근을 구하는 것이므로 결과는 $" + A + r"$입니다."),
            ]
            val = math.sqrt(a_val ** 2)
        else:
            steps = [
                ("식 쓰기", r"\sqrt{(-" + A + r")^2}",
                 "먼저 근호 안의 **(−" + A + ")²**을 계산합니다."),
                ("근호 안 계산", r"\sqrt{(-" + A + r")^2}=\sqrt{" + B + "}",
                 "(−" + A + ")²=" + B + "이므로 근호 안은 " + A + "²과 같습니다."),
                ("결과", r"\sqrt{(-" + A + r")^2}=" + A,
                 r"제곱근의 뜻에 따라 $" + B + r"$의 양의 제곱근을 구하는 것이므로 결과는 $" + A + r"$입니다."),
            ]
            val = math.sqrt((-a_val) ** 2)

        show_n = st.slider("단계 보기", min_value=1, max_value=3, value=1, key="t4_step")
        for i in range(show_n):
            title, latex_code, comment = steps[i]
            st.markdown("**" + str(i + 1) + "단계 · " + title + "**")
            st.latex(latex_code)
            st.markdown(comment)

        st.caption("💻 컴퓨터로 직접 계산한 값: " + fmt(round(val, 6)))

        if kind == 3:
            st.warning(
                r"⚠️ **주의!** $\sqrt{(-" + A + r")^2}$의 값은 $-" + A + r"$이 아니라 $" + A + r"$입니다. "
                r"$\sqrt{\phantom{x}}$는 항상 **양의 제곱근**을 뜻하기 때문이에요."
            )

        st.info(
            r"💡 **일반화:** 앞에 아무런 부호($-$ 등)가 붙지 않은 $\sqrt{\phantom{x}}$는 "
            r"언제나 **양의 제곱근**을 나타내므로 그 결과는 무조건 **양수**입니다."
        )

        st.divider()
        st.subheader("✍️ 탭 4 확인문제")
        mc_form(
            "form_d_check",
            r"**확인 문제**. $\sqrt{(-5)^2}$의 값은?",
            [r"$-5$", r"$5$", r"$25$", r"$-25$"],
            1,
            r"🎉 정답입니다! $(-5)^2=25$이고, $25$의 양의 제곱근은 $5$입니다.",
            "❌ 다시 생각해보세요.",
            hints=[
                r"❌ 앞에 아무런 부호가 없는 $\sqrt{\phantom{x}}$는 양의 제곱근을 뜻하므로 음수가 될 수 없습니다.",
                None,
                r"❌ 근호 안의 $(-5)^2=25$에 대해 양의 제곱근을 구해야 합니다.",
                r"❌ $(-5)^2=25$이며, $\sqrt{25}$는 양수입니다.",
            ],
        )

# =====================================================================
# 탭 5 : 연습문제
# =====================================================================
with tab5:
    st.subheader("📝 종합 형성평가")
    st.write("총 5문항입니다. 모든 문항에 답한 뒤 제출하면 자동으로 채점됩니다.")

    quiz = [
        {
            "q": r"$16$의 제곱근을 모두 구한 것은?",
            "opts": [r"$4$", r"$-4$", r"$\pm 4$", r"$\pm 8$"],
            "ans": 2,
            "exp": r"$x^2=16$을 만족하는 $x$는 $4$와 $-4$ 두 개이므로, $16$의 제곱근은 $\pm 4$입니다.",
        },
        {
            "q": r"다음 중 옳은 것은?",
            "opts": [
                r"$-4$의 제곱근은 $\pm 2$이다.",
                r"$0$의 제곱근은 $0$ 하나뿐이다.",
                r"$9$의 제곱근은 $3$ 하나뿐이다.",
                r"음수의 제곱근은 $1$개이다.",
            ],
            "ans": 1,
            "exp": r"$0$의 제곱근은 $0$ 하나뿐입니다. 양수는 제곱근이 $2$개, 음수는 제곱근이 존재하지 않아요.",
        },
        {
            "q": r"$25$의 음의 제곱근은?",
            "opts": [r"$5$", r"$-5$", r"$\pm 5$", "존재하지 않는다"],
            "ans": 1,
            "exp": r"$25$의 제곱근은 $\pm 5$이고, 그중 음수인 $-5$가 음의 제곱근입니다. ($-\sqrt{25}=-5$)",
        },
        {
            "q": r"$\sqrt{(-6)^2}+(-\sqrt{3})^2$의 값은?",
            "opts": [r"$3$", r"$9$", r"$12$", r"$45$"],
            "ans": 1,
            "exp": r"$\sqrt{(-6)^2}=\sqrt{36}=6$, $(-\sqrt{3})^2=3$이므로 $6+3=9$입니다.",
        },
        {
            "q": r"'음의 제곱근'과 '음수의 제곱근'에 대한 설명으로 옳은 것은?",
            "opts": [
                r"$4$의 음의 제곱근은 $-2$이고, $-4$의 제곱근은 존재하지 않는다.",
                r"$4$의 음의 제곱근은 존재하지 않고, $-4$의 제곱근은 $\pm 2$이다.",
                r"둘은 같은 말이라서 $4$의 음의 제곱근과 $-4$의 제곱근은 같다.",
                r"$-4$의 제곱근은 $-2$ 하나뿐이다.",
            ],
            "ans": 0,
            "exp": r"'음의 제곱근'은 제곱근 중 음수인 것($4$의 음의 제곱근 $=-2$), '음수의 제곱근'은 음수를 대상으로 한 제곱근($-4$의 제곱근)이므로 존재하지 않습니다.",
        },
    ]

    with st.form("form_e_quiz"):
        e_choices = []
        for i, item in enumerate(quiz):
            c = st.radio(
                "**" + str(i + 1) + ".** " + item["q"],
                item["opts"], index=None, key="t5_q" + str(i),
            )
            e_choices.append(c)
        e_submit = st.form_submit_button("제출하고 채점하기")

    if e_submit:
        if None in e_choices:
            st.warning("모든 문항에 답을 선택한 후 제출해 주세요.")
        else:
            total = len(quiz)
            score = 0
            for i, item in enumerate(quiz):
                chosen = item["opts"].index(e_choices[i])
                if chosen == item["ans"]:
                    score += 1
                    st.success("**" + str(i + 1) + "번** ✅ 정답! " + item["exp"])
                else:
                    st.error("**" + str(i + 1) + "번** ❌ 오답입니다. " + item["exp"])

            st.divider()
            st.subheader("🏆 최종 점수: " + str(score) + " / " + str(total))
            if score == total:
                st.success("🎉 완벽합니다! 제곱근의 뜻과 성질을 모두 이해했어요!")
                st.balloons()
            elif score >= total - 1:
                st.info("👍 훌륭해요! 틀린 문항의 해설만 한 번 더 확인해 보세요.")
            elif score >= total - 2:
                st.warning("💪 조금만 더! 탭 3(제곱근의 뜻)과 탭 4(제곱근의 성질)를 다시 복습해 보세요.")
            else:
                st.error("📚 천천히 다시 해 봐요. 탭 2~4를 차근차근 복습한 뒤 다시 도전해 보세요!")