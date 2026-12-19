'use client';

import { useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || '';

export default function Home() {
  const [source, setSource] = useState<File | null>(null);
  const [target, setTarget] = useState<File | null>(null);
  const [consent, setConsent] = useState(false);
  const [status, setStatus] = useState('');
  const [resultUrl, setResultUrl] = useState('');

  async function submit() {
    if (!source || !target || !consent) return;
    if (!API) { setStatus('سرویس پردازش هنوز به این وب‌سایت متصل نشده است.'); return; }
    setResultUrl('');
    setStatus('در حال پردازش تصاویر...');
    const data = new FormData();
    data.append('source', source);
    data.append('target', target);
    data.append('consent_confirmed', 'true');
    try {
      const response = await fetch(`${API}/api/jobs`, { method: 'POST', body: data });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || 'خطا در ارسال');
      if (!result.job_id) throw new Error('شناسه پردازش دریافت نشد');
      setStatus('درخواست ثبت شد؛ در صف پردازش قرار گرفت...');
      for (let attempt = 0; attempt < 300; attempt++) {
        await new Promise(resolve => setTimeout(resolve, 1500));
        const jobResponse = await fetch(`${API}/api/jobs/${result.job_id}`);
        const job = await jobResponse.json();
        if (!jobResponse.ok) throw new Error(job.detail || 'وضعیت پردازش دریافت نشد');
        if (job.status === 'completed' && job.result_url) {
          setResultUrl(`${API}${job.result_url}`);
          setStatus('پردازش با موفقیت انجام شد.');
          return;
        }
        if (job.status === 'failed') throw new Error(job.error || 'پردازش تصویر ناموفق بود');
        setStatus(job.status === 'queued' ? 'در صف پردازش ابری...' : 'تصویر در حال پردازش است...');
      }
      throw new Error('زمان انتظار به پایان رسید؛ وضعیت پردازش را بعداً بررسی کن.');
    } catch (error) {
      setStatus(error instanceof Error ? error.message : 'خطای نامشخص');
    }
  }

  const panel: React.CSSProperties = {
    background: '#171a22', border: '1px solid #303644', borderRadius: 18,
    padding: 22, minWidth: 0
  };

  return (
    <main style={{minHeight:'100vh',background:'#0c0e13',color:'#f4f5f7',fontFamily:'Arial,sans-serif',padding:'40px 20px'}}>
      <div style={{maxWidth:900,margin:'0 auto'}}>
        <div style={{color:'#a9b5ca',letterSpacing:3,fontSize:12}}>PRIVATE AI IMAGE STUDIO</div>
        <h1 style={{fontSize:42,margin:'12px 0'}}>FaceSwap <span style={{color:'#9c8cff'}}>AI</span></h1>
        <p style={{color:'#aab1bf',lineHeight:1.9}}>فضای پردازش تصویر با تأکید بر رضایت صاحبان تصاویر. اتصال موتور پردازش پس از استقرار سرور فعال می‌شود.</p>
        <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(240px,1fr))',gap:16,marginTop:30}}>
          <section style={panel}>
            <h2 style={{fontSize:18}}>۱. تصویر مرجع</h2>
            <p style={{color:'#9da6b6',fontSize:13}}>تصویر شخصی که با اجازه او از چهره‌اش استفاده می‌شود.</p>
            <input type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>setSource(e.target.files?.[0] || null)} />
            {source && <p style={{fontSize:12,color:'#b9c3d4'}}>{source.name}</p>}
          </section>
          <section style={panel}>
            <h2 style={{fontSize:18}}>۲. تصویر مقصد</h2>
            <p style={{color:'#9da6b6',fontSize:13}}>تصویری که اجازه ویرایش آن را دارید.</p>
            <input type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>setTarget(e.target.files?.[0] || null)} />
            {target && <p style={{fontSize:12,color:'#b9c3d4'}}>{target.name}</p>}
          </section>
        </div>
        <section style={{...panel,marginTop:16}}>
          <label style={{display:'flex',gap:10,lineHeight:1.8,fontSize:14}}>
            <input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)} />
            تأیید می‌کنم برای استفاده و ویرایش هر دو تصویر اجازه دارم و خروجی را برای جعل هویت یا فریب دیگران به کار نمی‌برم.
          </label>
          <button onClick={submit} disabled={!source || !target || !consent}
            style={{marginTop:20,padding:'13px 22px',border:0,borderRadius:12,background:'#9c8cff',color:'#101018',fontWeight:700,cursor:'pointer',opacity:(!source || !target || !consent)?0.45:1}}>
            بررسی و ارسال تصاویر
          </button>
          {status && <p role="status" style={{color:'#c7c0ff',fontSize:13,marginTop:18}}>{status}</p>}
          {resultUrl && <a href={resultUrl} target="_blank" rel="noreferrer" style={{display:'inline-block',marginTop:12,color:'#c7c0ff'}}>مشاهده و دریافت تصویر خروجی</a>}
        </section>
        <p style={{color:'#737d8e',fontSize:12,marginTop:24,lineHeight:1.8}}>نسخه توسعه: تصاویر فقط در مسیر موقت سرور ذخیره می‌شوند. پیش از استفاده واقعی، احراز هویت، حذف خودکار، ذخیره‌سازی رمزگذاری‌شده و برچسب‌گذاری خروجی باید اضافه شوند.</p>
      </div>
    </main>
  );
}
