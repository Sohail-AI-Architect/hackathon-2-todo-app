import { ImageResponse } from "next/og";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";
export default function OpenGraphImage() {
  return new ImageResponse(
    (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between", padding: "64px", background: "linear-gradient(135deg, #080f20 0%, #142240 55%, #1a2d4d 100%)", color: "#f5f1e8", fontFamily: "Georgia, serif" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div style={{ width: 56, height: 56, borderRadius: 16, border: "1px solid rgba(212,184,124,0.45)", display: "flex", alignItems: "center", justifyContent: "center", color: "#d4b87c", fontSize: 30 }}>T</div>
          <div style={{ display: "flex", flexDirection: "column" }}>
            <div style={{ fontSize: 34, fontWeight: 700 }}>TaskFlow</div>
            <div style={{ fontSize: 16, color: "rgba(245,241,232,0.65)", letterSpacing: 4 }}>AI TODO WORKSPACE</div>
          </div>
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          <div style={{ fontSize: 72, lineHeight: 1.05, maxWidth: 920 }}>Your work, beautifully organized.</div>
          <div style={{ fontSize: 28, color: "rgba(245,241,232,0.72)", maxWidth: 860 }}>Tasks · Analytics · AI Chat Assistant · Dark/Light</div>
        </div>
        <div style={{ display: "flex", gap: 18, color: "#d4b87c", fontSize: 20 }}><span>Next.js</span><span style={{ color: "rgba(245,241,232,0.35)" }}>•</span><span>FastAPI</span><span style={{ color: "rgba(245,241,232,0.35)" }}>•</span><span>AI Chat</span></div>
      </div>
    ),
    size
  );
}
