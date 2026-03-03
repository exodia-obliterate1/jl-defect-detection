// ── Loading ─────────────────────────────────────────────
function showLoading(text) {
    document.getElementById('loading-text').textContent = text || 'Analyzing image...';
    document.getElementById('loading').classList.remove('hidden');
}
function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

// ── Helpers ─────────────────────────────────────────────
function fmt(num) {
    if (!num) return null;
    const d = num.replace(/\s/g, '');
    if (d.length === 12) return `${d.slice(0,4)}  ${d.slice(4,8)}  ${d.slice(8,12)}`;
    return d;
}

function diffDigits(a, b) {
    if (!a || !b) return b || '--';
    const da = a.replace(/\s/g, '');
    const db = b.replace(/\s/g, '');
    let html = '';
    for (let i = 0; i < db.length; i++) {
        if (i === 4 || i === 8) html += '<span class="text-white/10">&thinsp;</span>';
        if (i < da.length && da[i] === db[i]) {
            html += `<span class="text-white/25">${db[i]}</span>`;
        } else {
            html += `<span class="text-red-400 font-bold">${db[i]}</span>`;
        }
    }
    return html;
}

// ── Result Renderer ─────────────────────────────────────
function renderResult(r) {
    const stamped = r.stamped_number;
    const barcode = r.barcode_number;
    const stFmt = fmt(stamped);
    const bcFmt = fmt(barcode);

    // ── PASS ────────────────────────────────────────────
    if (r.status === 'pass') return `
    <div class="result-card result-pass rounded-2xl overflow-hidden">
        <!-- Hero -->
        <div class="px-6 sm:px-8 pt-8 pb-6 text-center">
            <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-emerald-500/10 text-emerald-400 icon-ring mb-5">
                <svg class="w-10 h-10" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
            </div>
            <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 mb-4">
                <div class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></div>
                <span class="text-emerald-400 text-xs font-bold uppercase tracking-widest">Verification Passed</span>
            </div>
            <h3 class="text-2xl sm:text-3xl font-extrabold text-white/90 mt-1">Product is Correct</h3>
            <p class="text-white/30 text-sm mt-2 max-w-sm mx-auto">The stamped number and barcode label match perfectly. No defect detected.</p>
        </div>

        <!-- Number Display -->
        <div class="mx-6 sm:mx-8 mb-6 p-5 rounded-xl bg-black/20 border border-emerald-500/10 text-center">
            <div class="text-[10px] uppercase tracking-[0.2em] text-emerald-400/50 font-semibold mb-2">Verified Number</div>
            <div class="num text-3xl sm:text-4xl font-bold text-emerald-400 tracking-widest">${stFmt}</div>
            <div class="flex items-center justify-center gap-2 mt-3 text-emerald-400/40 text-xs">
                <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/></svg>
                Stamped &amp; barcode values are identical
            </div>
        </div>

        <!-- Footer -->
        <div class="px-6 sm:px-8 py-3.5 border-t border-white/[0.04] flex items-center justify-between text-[11px] text-white/20">
            <div class="flex items-center gap-1.5">
                <img src="${r.thumbnail}" class="w-5 h-5 rounded object-cover opacity-50"/>
                <span>${r.filename}</span>
            </div>
            <div class="flex items-center gap-1">
                <svg class="w-3 h-3 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                ${r.total_time_s}s
            </div>
        </div>
    </div>`;

    // ── FAIL ────────────────────────────────────────────
    if (r.status === 'fail') return `
    <div class="result-card result-fail rounded-2xl overflow-hidden">
        <!-- Hero -->
        <div class="px-6 sm:px-8 pt-8 pb-6 text-center">
            <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-red-500/10 text-red-400 icon-ring mb-5">
                <svg class="w-10 h-10" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
                </svg>
            </div>
            <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-red-500/10 border border-red-500/20 mb-4">
                <div class="w-2 h-2 rounded-full bg-red-400 animate-pulse"></div>
                <span class="text-red-400 text-xs font-bold uppercase tracking-widest">Defect Detected</span>
            </div>
            <h3 class="text-2xl sm:text-3xl font-extrabold text-white/90 mt-1">Barcode Mismatch</h3>
            <p class="text-white/30 text-sm mt-2 max-w-sm mx-auto">The barcode label does not match the stamped number. A wrong barcode sticker was applied.</p>
        </div>

        <!-- Comparison -->
        <div class="mx-6 sm:mx-8 mb-2 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <!-- Stamped -->
            <div class="p-4 rounded-xl bg-black/20 border border-white/[0.04]">
                <div class="flex items-center gap-2 mb-3">
                    <div class="w-6 h-6 rounded-md bg-white/5 flex items-center justify-center">
                        <svg class="w-3.5 h-3.5 text-white/30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>
                    </div>
                    <span class="text-[10px] uppercase tracking-[0.15em] text-white/30 font-semibold">Stamped Number</span>
                </div>
                <div class="num text-2xl font-bold text-white/80">${stFmt}</div>
            </div>
            <!-- Barcode -->
            <div class="p-4 rounded-xl bg-black/20 border border-red-500/10">
                <div class="flex items-center gap-2 mb-3">
                    <div class="w-6 h-6 rounded-md bg-red-500/8 flex items-center justify-center">
                        <svg class="w-3.5 h-3.5 text-red-400/50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z"/></svg>
                    </div>
                    <span class="text-[10px] uppercase tracking-[0.15em] text-red-400/40 font-semibold">Barcode Number</span>
                </div>
                <div class="num text-2xl font-bold">${diffDigits(stamped, barcode)}</div>
            </div>
        </div>

        <!-- Mismatch callout -->
        <div class="mx-6 sm:mx-8 mb-6 mt-3 flex items-start gap-3 p-3.5 rounded-lg bg-red-500/[0.04] border border-red-500/10">
            <svg class="w-4 h-4 text-red-400/60 mt-0.5 shrink-0" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
            <div>
                <p class="text-xs text-red-300/70 font-medium">Wrong barcode sticker detected</p>
                <p class="text-[11px] text-white/20 mt-0.5">The barcode label was likely applied from a different product batch. This item should be quarantined for relabeling.</p>
            </div>
        </div>

        <!-- Footer -->
        <div class="px-6 sm:px-8 py-3.5 border-t border-white/[0.04] flex items-center justify-between text-[11px] text-white/20">
            <div class="flex items-center gap-1.5">
                <img src="${r.thumbnail}" class="w-5 h-5 rounded object-cover opacity-50"/>
                <span>${r.filename}</span>
            </div>
            <div class="flex items-center gap-3">
                ${r.barcode_raw ? `<span class="num text-[10px] opacity-40">RAW ${r.barcode_raw}</span>` : ''}
                <div class="flex items-center gap-1">
                    <svg class="w-3 h-3 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                    ${r.total_time_s}s
                </div>
            </div>
        </div>
    </div>`;

    // ── ERROR ───────────────────────────────────────────
    return `
    <div class="result-card result-error rounded-2xl overflow-hidden">
        <!-- Hero -->
        <div class="px-6 sm:px-8 pt-8 pb-6 text-center">
            <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-amber-500/10 text-amber-400 icon-ring mb-5">
                <svg class="w-10 h-10" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
            </div>
            <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-amber-500/10 border border-amber-500/20 mb-4">
                <div class="w-2 h-2 rounded-full bg-amber-400 animate-pulse"></div>
                <span class="text-amber-400 text-xs font-bold uppercase tracking-widest">Could Not Verify</span>
            </div>
            <h3 class="text-2xl sm:text-3xl font-extrabold text-white/90 mt-1">Image Unreadable</h3>
            <p class="text-white/30 text-sm mt-2 max-w-sm mx-auto">${r.detail}</p>
        </div>

        <!-- Partial data -->
        <div class="mx-6 sm:mx-8 mb-6 p-4 rounded-xl bg-black/20 border border-amber-500/10">
            <div class="grid grid-cols-2 gap-4 text-center">
                <div>
                    <div class="text-[10px] uppercase tracking-[0.15em] text-white/20 font-semibold mb-1">Stamped</div>
                    <div class="num text-base font-semibold ${stamped ? 'text-white/60' : 'text-white/15'}">${stFmt || '--'}</div>
                </div>
                <div>
                    <div class="text-[10px] uppercase tracking-[0.15em] text-white/20 font-semibold mb-1">Barcode</div>
                    <div class="num text-base font-semibold ${barcode ? 'text-white/60' : 'text-white/15'}">${bcFmt || '--'}</div>
                </div>
            </div>
        </div>

        <!-- Tips -->
        <div class="mx-6 sm:mx-8 mb-6 space-y-2">
            <p class="text-[10px] uppercase tracking-[0.15em] text-white/20 font-semibold">Tips for better results</p>
            <div class="flex items-start gap-2.5 text-xs text-white/25">
                <span class="text-amber-400/40 mt-0.5">1.</span>
                <span>Use a direct camera photo instead of WhatsApp-compressed images</span>
            </div>
            <div class="flex items-start gap-2.5 text-xs text-white/25">
                <span class="text-amber-400/40 mt-0.5">2.</span>
                <span>Ensure the barcode label and stamped text are both clearly visible</span>
            </div>
            <div class="flex items-start gap-2.5 text-xs text-white/25">
                <span class="text-amber-400/40 mt-0.5">3.</span>
                <span>Take the photo in good lighting without shadows across the label</span>
            </div>
        </div>

        <!-- Footer -->
        <div class="px-6 sm:px-8 py-3.5 border-t border-white/[0.04] flex items-center justify-between text-[11px] text-white/20">
            <div class="flex items-center gap-1.5">
                <img src="${r.thumbnail}" class="w-5 h-5 rounded object-cover opacity-50"/>
                <span>${r.filename}</span>
            </div>
            <div class="flex items-center gap-1">
                <svg class="w-3 h-3 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                ${r.total_time_s}s
            </div>
        </div>
    </div>`;
}

// ── Drop Zone Setup ─────────────────────────────────────
const drop = document.getElementById('drop-zone');
const input = document.getElementById('file-input');

drop.addEventListener('click', () => input.click());
drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('dragover'); });
drop.addEventListener('dragleave', () => drop.classList.remove('dragover'));
drop.addEventListener('drop', e => {
    e.preventDefault();
    drop.classList.remove('dragover');
    handleFile(e.dataTransfer.files);
});
input.addEventListener('change', () => { if (input.files.length) handleFile(input.files); });

// ── API Call ────────────────────────────────────────────
async function handleFile(files) {
    if (!files.length) return;
    const form = new FormData();
    form.append('file', files[0]);
    form.append('engine', 'paddleocr');

    showLoading('Analyzing image...');
    try {
        const res = await fetch('/api/analyze', { method: 'POST', body: form });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || res.statusText);
        }
        const data = await res.json();
        const area = document.getElementById('result-area');
        area.innerHTML = renderResult(data);
        area.classList.remove('hidden');
        area.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (e) {
        alert('Analysis failed: ' + e.message);
    } finally {
        hideLoading();
    }
}
