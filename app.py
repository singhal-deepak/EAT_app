import streamlit as st
import streamlit.components.v1 as components
import time

st.set_page_config(page_title="EAT.", layout="wide")

if "go" not in st.session_state:
    st.session_state.go = False

# ---------------- STYLE ----------------
st.markdown("""
<style>
.block-container { padding: 0; }
header, footer { visibility: hidden; }

/* Background */
.stApp {
    background: radial-gradient(circle at 30% 20%, #1a1a1a 0%, #0f0f0f 50%, #000 100%);
    overflow: hidden;
}

/* Rotating glow */
.stApp::before {
    content: "";
    position: fixed;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(255,120,0,0.08) 0%, transparent 60%);
    animation: rotateBg 40s linear infinite;
}

@keyframes rotateBg {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Mouse spotlight */
#spotlight {
    position: fixed;
    width: 600px;
    height: 600px;
    pointer-events: none;
    background: radial-gradient(circle, rgba(0,255,150,0.15) 0%, transparent 60%);
    border-radius: 50%;
    transform: translate(-50%, -50%);
    z-index: 1;
}

/* Center */
.center {
    position: relative;
    z-index: 10;
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
}

/* Logo */
.eat-title {
    font-size: 160px;
    font-weight: 900;
    letter-spacing: 14px;
    cursor: pointer;
    background: linear-gradient(90deg, #ff8c00, #00ff99);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: breathe 4s ease-in-out infinite;
    transition: all 0.4s ease;
}

@keyframes breathe {
    0% { transform: scale(1); }
    50% { transform: scale(1.04); }
    100% { transform: scale(1); }
}

.eat-title:hover {
    transform: scale(1.08);
    filter: drop-shadow(0 0 45px rgba(255,140,0,0.7));
}

/* Floating food */
.food {
    position: absolute;
    font-size: 45px;
    opacity: 0.9;
    filter: drop-shadow(0 0 15px rgba(255,140,0,0.6));
    animation: drift linear infinite;
}

.layer1 { animation-duration: 28s; }
.layer2 { animation-duration: 38s; }
.layer3 { animation-duration: 48s; }

@keyframes drift {
    0%   { transform: translate(0,0) rotate(0deg); }
    25%  { transform: translate(200px,-300px) rotate(90deg); }
    50%  { transform: translate(-300px,-100px) rotate(180deg); }
    75%  { transform: translate(150px,200px) rotate(270deg); }
    100% { transform: translate(0,0) rotate(360deg); }
}

/* Flash transition */
.flash {
    position: fixed;
    width: 100%;
    height: 100%;
    background: #111;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.7s ease;
    z-index: 100;
}

.flash.active { opacity: 1; }

.zoom-out {
    animation: explode 1s forwards;
}

@keyframes explode {
    0% { transform: scale(1); opacity: 1; }
    100% { transform: scale(4); opacity: 0; }
}
</style>
""", unsafe_allow_html=True)

# ---------------- UI ----------------
st.markdown("""
<div id="spotlight"></div>
<div class="flash" id="flash"></div>

<div class="center">
    <div id="eat" class="eat-title">EAT.</div>
</div>

<!-- Floating food -->
<div class="food layer1" style="top:5%; left:5%;">🍕</div>
<div class="food layer2" style="top:15%; right:8%;">🍌</div>
<div class="food layer3" style="bottom:10%; left:10%;">🥦</div>
<div class="food layer1" style="bottom:8%; right:5%;">🍗</div>
<div class="food layer2" style="top:40%; left:2%;">🥕</div>
<div class="food layer3" style="top:60%; right:2%;">🍎</div>
<div class="food layer1" style="bottom:30%; left:85%;">🥑</div>
""", unsafe_allow_html=True)

# Hidden button
hidden = st.button("GO", key="hidden_btn")

if hidden:
    st.session_state.go = True

# ---------------- JAVASCRIPT ----------------
components.html("""
<script>
function waitForElements() {
    const eat = window.parent.document.getElementById("eat");
    const flash = window.parent.document.getElementById("flash");
    const spotlight = window.parent.document.getElementById("spotlight");

    const buttons = window.parent.document.querySelectorAll('button');
    let hiddenButton = null;

    buttons.forEach(btn => {
        if (btn.innerText.trim() === "GO") {
            hiddenButton = btn;
        }
    });

    if (!eat || !flash || !hiddenButton) {
        setTimeout(waitForElements, 100);
        return;
    }

    // Mouse spotlight
    window.parent.document.addEventListener("mousemove", e => {
        if (spotlight) {
            spotlight.style.left = e.clientX + "px";
            spotlight.style.top = e.clientY + "px";
        }
    });

    eat.addEventListener("click", function() {

        const rect = eat.getBoundingClientRect();
        const x = rect.left + rect.width/2;
        const y = rect.top + rect.height/2;

        // Particle explosion
        for (let i = 0; i < 80; i++) {
            const p = window.parent.document.createElement("div");
            p.style.position = "fixed";
            p.style.width = "6px";
            p.style.height = "6px";
            p.style.background = "#ff8c00";
            p.style.borderRadius = "50%";
            p.style.left = x + "px";
            p.style.top = y + "px";
            window.parent.document.body.appendChild(p);

            const angle = Math.random() * 2 * Math.PI;
            const dist = Math.random() * 300;
            const dx = Math.cos(angle) * dist;
            const dy = Math.sin(angle) * dist;

            p.animate([
                { transform: "translate(0,0)", opacity: 1 },
                { transform: `translate(${dx}px, ${dy}px)`, opacity: 0 }
            ], { duration: 1000, easing: "ease-out" });

            setTimeout(() => p.remove(), 1000);
        }

        eat.classList.add("zoom-out");
        setTimeout(() => flash.classList.add("active"), 700);

        setTimeout(() => {
            hiddenButton.click();
        }, 1200);
    });
}
waitForElements();
</script>
""", height=0)

# ---------------- PAGE SWITCH ----------------
if st.session_state.go:
    time.sleep(0.2)
    st.switch_page("pages/app_upload.py")
