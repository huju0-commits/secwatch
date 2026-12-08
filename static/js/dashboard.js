function drawTrend(data) {
    const canvas = document.getElementById('trend');
    const ctx = canvas.getContext('2d');
    const w = canvas.width, h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    ctx.font = '12px sans-serif';
    const max = Math.max(1, ...data.map(x => x.count));
    for (let i = 0; i <= 4; i++) {
        const y = 15 + i * 48;
        ctx.strokeStyle = '#34465b'; ctx.beginPath(); ctx.moveTo(42,y); ctx.lineTo(w-10,y); ctx.stroke();
        ctx.fillStyle = '#aab9c9'; ctx.fillText(Math.round(max*(4-i)/4), 4,y+4);
    }
    if (!data.length) {ctx.fillText('로그를 생성하면 그래프가 표시됩니다.', 65,110); return;}
    const step = (w-60)/data.length;
    data.forEach((item,i) => {
        const x = 48+i*step, bar = item.count/max*192;
        ctx.fillStyle = '#45c8b6'; ctx.fillRect(x,207-bar,Math.max(3,step*0.65),bar);
        ctx.fillStyle = '#aab9c9'; ctx.fillText(item.time.slice(-5),x,226);
    });
}
function updateTable(logs) {
    const body = document.getElementById('log-body'); body.replaceChildren();
    if (!logs.length) {const tr=body.insertRow(); const td=tr.insertCell(); td.colSpan=7; td.textContent='로그가 없습니다.'; return;}
    logs.forEach(log => {
        const tr=body.insertRow();
        ['id','timestamp','ip_address','username','event_type'].forEach(key => {tr.insertCell().textContent=log[key];});
        const badge=document.createElement('span'); badge.className='badge '+log.risk_level; badge.textContent=log.risk_level; tr.insertCell().append(badge);
        const link=document.createElement('a'); link.href='/logs/'+log.id; link.textContent='보기'; tr.insertCell().append(link);
    });
}
async function refresh() {
    try {
        const response=await fetch(apiUrl); if(!response.ok) throw new Error('HTTP '+response.status);
        const data=await response.json();
        Object.entries(data.summary).forEach(([key,value]) => {document.getElementById('stat-'+key).textContent=value;});
        updateTable(data.logs); drawTrend(data.trend);
        document.getElementById('connection').textContent='● 서버 응답 정상';
    } catch(error) {document.getElementById('connection').textContent='● 조회 실패';}
}
drawTrend(initialTrend); setInterval(refresh,3000);
