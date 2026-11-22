const $ = (id) => document.getElementById(id);
let currentContent = "";

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
}
function renderContent(text, sources) {
  const lines = text.split(/\r?\n/);
  let html = "";
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    if (trimmed.startsWith("## ")) html += `<h2>${escapeHtml(trimmed.slice(3))}</h2>`;
    else if (/^[-*•]\s/.test(trimmed)) html += `<p>• ${escapeHtml(trimmed.replace(/^[-*•]\s/, ""))}</p>`;
    else html += `<p>${escapeHtml(trimmed)}</p>`;
  }
  if (sources && sources.length) {
    html += "<h2>VERIFIED WEB SOURCES</h2>";
    for (const s of sources) {
      const url = String(s.url || "");
      if (url.startsWith("https://") || url.startsWith("http://")) {
        html += `<a class="source-link" href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.title || url)} ↗</a>`;
      }
    }
  }
  return html;
}
async function loadStats() {
  try { const r=await fetch("/api/stats"); const d=await r.json(); $("totalStat").textContent=d.total; $("uniqueStat").textContent=d.unique; } catch {}
}
async function loadHistory() {
  try {
    const r=await fetch("/api/history"); const d=await r.json();
    $("historyList").innerHTML = d.items.length ? d.items.map(x =>
      `<div class="history-item"><div><b>${escapeHtml(x.keyword)}</b><div class="muted">${escapeHtml(x.created_at)}</div></div><button onclick="openHistory(${x.id})">Open result ↗</button></div>`
    ).join("") : '<p class="muted">No research yet. Start with a keyword above.</p>';
  } catch {}
}
async function openHistory(id) {
  const r=await fetch(`/api/history/${id}`); const d=await r.json();
  if (!r.ok) return;
  currentContent=d.content;
  $("resultSection").classList.remove("hidden");
  $("resultTitle").textContent=d.keyword;
  $("resultContent").innerHTML=renderContent(d.content, []);
  $("errorBox").classList.add("hidden");
  $("resultSection").scrollIntoView({behavior:"smooth"});
}
$("generateBtn").addEventListener("click", async () => {
  const keyword=$("keyword").value.trim();
  if (keyword.length<2) { alert("Please enter a keyword first."); $("keyword").focus(); return; }
  $("resultSection").classList.remove("hidden");
  $("loading").classList.remove("hidden");
  $("errorBox").classList.add("hidden");
  $("resultContent").innerHTML="";
  $("resultTitle").textContent=keyword;
  $("generateBtn").disabled=true;
  $("generateBtn").textContent="Researching…";
  $("resultSection").scrollIntoView({behavior:"smooth"});
  try {
    const r=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({
      keyword, audience:$("audience").value, tone:$("tone").value, length:$("length").value
    })});
    const d=await r.json();
    if (!r.ok) throw new Error(d.error || "Something went wrong.");
    currentContent=d.content;
    $("resultContent").innerHTML=renderContent(d.content,d.sources);
    await loadStats(); await loadHistory();
  } catch(err) {
    $("errorBox").textContent=err.message;
    $("errorBox").classList.remove("hidden");
  } finally {
    $("loading").classList.add("hidden");
    $("generateBtn").disabled=false;
    $("generateBtn").innerHTML='<span>✦</span> Research & Generate <b>→</b>';
  }
});
$("copyAll").addEventListener("click", async () => {
  if (!currentContent) return;
  try { await navigator.clipboard.writeText(currentContent); $("copyAll").textContent="Copied ✓"; setTimeout(()=>$("copyAll").textContent="Copy all",1500); }
  catch { alert("Copy is unavailable in this browser context."); }
});
loadStats(); loadHistory();
