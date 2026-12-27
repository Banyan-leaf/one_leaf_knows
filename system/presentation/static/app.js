// system/presentation/static/app.js
document.getElementById('encode-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('title').value.trim();
    const type = document.getElementById('type').value.trim();
    const tags = document.getElementById('tags').value.split(',').map(t => t.trim()).filter(t => t);
    const core_text = document.getElementById('core_text').value;
    const edgesStr = document.getElementById('edges').value;
    const node_id = document.getElementById('node_id').value;

    let graph_edges = [];
    if (edgesStr) {
        graph_edges = edgesStr.split(';').map(pair => {
            const parts = pair.split(',');
            if (parts.length === 2) return [parts[0].trim(), parts[1].trim()];
            return null;
        }).filter(Boolean);
    }

    const resultDiv = document.getElementById('result');
    resultDiv.innerHTML = '提交中...';

    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 20000);

    try {
        const res = await fetch('/api/v2/entity/encode', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title,
                type,
                subject_tags: tags,
                core_text,
                graph_edges,
                node_id
            }),
            signal: controller.signal
        });
        clearTimeout(timeout);

        const text = await res.text();
        let data;
        try {
            data = JSON.parse(text);
        } catch {
            throw new Error(`服务器返回非 JSON: ${text}`);
        }

        if (!res.ok) {
            const msg = data.detail || JSON.stringify(data);
            throw new Error(`错误 ${res.status}: ${msg}`);
        }

        resultDiv.innerHTML = `
            <h2>编码成功</h2>
            <p><strong>UUID:</strong> ${data.uuid}</p>
            <p><strong>G_Sub:</strong> ${data.g_sub}</p>
            <p><strong>G_Net:</strong> ${data.g_net}</p>
            <p><strong>状态:</strong> ${data.g_net_status}</p>
            <p><a href="/detail.html?uuid=${data.uuid}">查看详情</a> |
            <a href="/admin.html">管理面板</a></p>
        `;
    } catch (err) {
        clearTimeout(timeout);
        if (err.name === 'AbortError') {
            resultDiv.innerHTML = '<p style="color:red">请求超时，请检查服务端是否卡住</p>';
        } else {
            resultDiv.innerHTML = `<p style="color:red">请求失败: ${err.message}</p>`;
        }
        console.error(err);
    }
});