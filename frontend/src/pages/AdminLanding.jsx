import { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { 
  Layout, Settings2, Plus, Trash2, Save, Clock, X, Monitor, Heart, HelpCircle, Pencil
} from 'lucide-react';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import api from '../api/axios';
import { toast } from 'react-hot-toast';

const AdminLanding = () => {
  const location = useLocation();
  const [activeTab, setActiveTab] = useState('sections');
  const [loading, setLoading] = useState(false);

  const [sections, setSections] = useState([]);
  const [services, setServices] = useState([]);
  const [hours, setHours] = useState([]);
  const [faqs, setFaqs] = useState([]);
  const [faqSearchQuery, setFaqSearchQuery] = useState('');

  const [editingSection, setEditingSection] = useState(null);
  const [showServiceForm, setShowServiceForm] = useState(false);
  const [serviceForm, setServiceForm] = useState({ title: '', description: '', category: 'digital', icon: 'MessageCircle', order_number: 0 });
  const [showFaqForm, setShowFaqForm] = useState(false);
  const [faqForm, setFaqForm] = useState({ question: '', answer: '', category: 'umum', is_active: true });

  const fetchData = async () => {
    try {
      setLoading(true);
      if (activeTab === 'sections') {
        const res = await api.get('/admin/landing/sections');
        setSections(res.data);
      } else if (activeTab === 'services') {
        const res = await api.get('/admin/landing/services');
        setServices(res.data);
      } else if (activeTab === 'hours') {
        const res = await api.get('/admin/landing/hours');
        setHours(res.data);
      } else if (activeTab === 'faq') {
        const res = await api.get('/faqs');
        setFaqs(res.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const tab = params.get('tab');
    if (tab) setActiveTab(tab);
  }, [location]);

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const handleUpdateSection = async (e) => {
    e.preventDefault();
    try {
      await api.put(`/admin/landing/sections/${editingSection.section_name}`, editingSection);
      setEditingSection(null);
      toast.success('Section updated');
      fetchData();
    } catch (err) {
      toast.error('Failed to update section');
    }
  };

  const handleSaveService = async (e) => {
    e.preventDefault();
    try {
      if (serviceForm.id) await api.put(`/admin/landing/services/${serviceForm.id}`, serviceForm);
      else await api.post('/admin/landing/services', serviceForm);
      setShowServiceForm(false);
      fetchData();
      toast.success('Layanan disimpan');
    } catch (err) {
      toast.error('Gagal menyimpan layanan');
    }
  };

  const handleDeleteService = async (id) => {
    if (!window.confirm('Hapus layanan ini?')) return;
    try {
      await api.delete(`/admin/landing/services/${id}`);
      fetchData();
      toast.success('Layanan dihapus');
    } catch (err) {
      toast.error('Gagal menghapus layanan');
    }
  };

  const handleUpdateHours = async () => {
    try {
      await api.put('/admin/landing/hours', hours);
      toast.success('Jam operasional diperbarui');
      fetchData();
    } catch (err) {
      toast.error('Gagal memperbarui jam');
    }
  };

  const handleSaveFaq = async (e) => {
    e.preventDefault();
    try {
      if (faqForm.id) await api.patch(`/faqs/${faqForm.id}`, faqForm);
      else await api.post('/faqs', faqForm);
      setShowFaqForm(false);
      fetchData();
      toast.success('FAQ disimpan');
    } catch (err) {
      toast.error('Gagal menyimpan FAQ');
    }
  };

  const handleDeleteFaq = async (id) => {
    if (!window.confirm('Hapus FAQ ini?')) return;
    try {
      await api.delete(`/faqs/${id}`);
      fetchData();
      toast.success('FAQ dihapus');
    } catch (err) {
      toast.error('Gagal menghapus FAQ');
    }
  };

  return (
    <div className="min-h-screen bg-brand-cream/40 flex flex-col font-sans antialiased">
      <Navbar />
      <div className="flex flex-1">
        <Sidebar />
        <main className="flex-1 p-10 space-y-16 max-w-7xl mx-auto w-full">
          {/* Header */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-10 bg-slate-900 p-12 rounded-[4rem] border-4 border-white/10 shadow-2xl relative overflow-hidden group">
            <div className="absolute right-0 top-0 w-64 h-64 bg-brand-blue/10 rounded-full -mr-32 -mt-32 blur-3xl group-hover:scale-150 transition-transform duration-1000"></div>
            <div className="space-y-4 relative z-10">
              <h1 className="text-5xl font-black text-white tracking-tighter uppercase italic leading-none">Konfigurasi Landing</h1>
              <p className="text-brand-soft-blue text-lg font-bold uppercase tracking-widest italic opacity-90">Public Content & Brand Governance Hub</p>
            </div>
            <div className="flex flex-wrap gap-4 bg-white/15 p-5 rounded-[2.5rem] border-2 border-white/20 backdrop-blur-md relative z-10 shadow-2xl">
              {[
                { id: 'sections', label: 'Sections', icon: Layout },
                { id: 'services', label: 'Services', icon: Heart },
                { id: 'hours', label: 'Hours', icon: Clock },
                { id: 'faq', label: 'FAQ', icon: HelpCircle }
              ].map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-10 py-5 rounded-[1.8rem] font-black text-xs uppercase tracking-[0.2em] transition-all flex items-center gap-4 border-2 ${
                    activeTab === tab.id 
                      ? 'bg-brand-blue text-white shadow-2xl shadow-brand-blue/50 scale-110 border-white' 
                      : 'text-brand-soft-blue border-white/10 hover:text-white hover:bg-white/10 transition-all italic'
                  }`}
                >
                  <tab.icon size={18} strokeWidth={2.5} /> {tab.label}
                </button>
              ))}
            </div>
          </div>

          <div className="animate-in fade-in slide-in-from-bottom-2 duration-500">
            {activeTab === 'sections' && (
              <div className="grid grid-cols-1 gap-8">
                {sections.map(s => (
                  <div key={s.id} className="bg-white rounded-[3rem] border-2 border-slate-100 shadow-xl p-10 space-y-8 hover:border-brand-blue/20 transition-all group relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-32 h-32 bg-brand-blue/[0.02] rounded-full -mr-16 -mt-16"></div>
                    <div className="flex items-center justify-between relative z-10">
                      <div className="flex items-center gap-5">
                        <div className="p-4 bg-brand-soft-blue/30 text-brand-blue rounded-2xl group-hover:scale-110 transition-transform shadow-inner border border-brand-blue/5">
                          <Monitor size={28} strokeWidth={2.5} />
                        </div>
                        <h3 className="font-black text-slate-900 uppercase text-lg tracking-tight italic">{s.section_name}</h3>
                      </div>
                      <button 
                        onClick={() => setEditingSection(s)}
                        className="bg-brand-blue text-white px-8 py-3 rounded-2xl text-[11px] font-black uppercase tracking-[0.2em] transition-all shadow-xl hover:bg-slate-900 hover:-translate-y-1 active:scale-95 italic border border-white/20"
                      >
                        Edit Structure
                      </button>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-10 pt-8 border-t border-slate-50 relative z-10">
                      <div className="space-y-3">
                        <p className="text-[10px] font-black text-brand-blue uppercase tracking-[0.3em] opacity-40">Section Title</p>
                        <p className="text-xl font-black text-slate-900 uppercase tracking-tight leading-tight italic">{s.title}</p>
                      </div>
                      <div className="space-y-3">
                        <p className="text-[10px] font-black text-brand-blue uppercase tracking-[0.3em] opacity-40">Description Preview</p>
                        <p className="text-sm text-slate-600 font-bold italic leading-relaxed opacity-80">{s.subtitle}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'services' && (
              <div className="space-y-8">
                <div className="flex justify-between items-center bg-white p-8 rounded-[2.5rem] border border-brand-blue/10 shadow-sm">
                  <div className="space-y-1">
                    <h2 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">Layanan & Fitur</h2>
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Manage clinical & digital service portfolio</p>
                  </div>
                  <button onClick={() => { setServiceForm({ title: '', description: '', category: 'digital', icon: 'MessageCircle', order_number: 0 }); setShowServiceForm(true); }} className="bg-brand-blue text-white px-8 py-4 rounded-2xl transition-all font-black uppercase tracking-[0.2em] flex items-center gap-3 text-[10px] shadow-xl hover:bg-slate-900 hover:-translate-y-1 active:scale-95 italic border border-white/20">
                    <Plus size={18} strokeWidth={3} /> Tambah Layanan
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  {services.map(s => (
                    <div key={s.id} className="bg-white rounded-[2.5rem] border-2 border-slate-100 shadow-lg p-8 hover:border-brand-blue transition-all group relative overflow-hidden">
                      <div className="flex items-center justify-between mb-6">
                        <span className="px-4 py-1.5 bg-brand-soft-blue text-brand-blue rounded-xl text-[10px] font-black uppercase tracking-widest border border-brand-blue/10 italic">{s.category}</span>
                        <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-all">
                          <button onClick={() => { setServiceForm(s); setShowServiceForm(true); }} className="p-3 bg-slate-50 text-slate-400 hover:text-brand-blue hover:bg-white rounded-xl transition-all shadow-sm border border-slate-100"><Pencil size={16} /></button>
                          <button onClick={() => handleDeleteService(s.id)} className="p-3 bg-red-50 text-slate-400 hover:text-brand-red hover:bg-white rounded-xl transition-all shadow-sm border border-red-100"><Trash2 size={16} /></button>
                        </div>
                      </div>
                      <h3 className="text-xl font-black text-slate-900 mb-3 group-hover:text-brand-blue transition-colors italic leading-none">{s.title}</h3>
                      <p className="text-sm text-slate-600 leading-relaxed italic font-bold opacity-70">{s.description}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'hours' && (
              <div className="bg-white rounded-[3rem] border-2 border-slate-100 shadow-2xl overflow-hidden">
                <div className="p-10 border-b border-slate-50 flex items-center justify-between bg-slate-50/30">
                  <div className="space-y-1">
                    <h2 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">Jam Operasional Platform</h2>
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Set clinical availability windows</p>
                  </div>
                  <button onClick={handleUpdateHours} className="bg-brand-blue text-white px-10 py-4 rounded-2xl font-black text-[10px] uppercase tracking-[0.2em] transition-all shadow-xl hover:bg-slate-900 active:scale-95 italic border border-white/20">
                    Sync Changes
                  </button>
                </div>
                <div className="divide-y divide-slate-50">
                  {hours.map((h, i) => (
                    <div key={h.id} className="p-8 grid grid-cols-1 md:grid-cols-12 gap-6 items-center hover:bg-brand-cream/10 transition-colors">
                      <div className="md:col-span-2 font-black text-slate-900 text-sm uppercase italic tracking-tight">{h.day}</div>
                      <div className="md:col-span-4 flex items-center gap-4">
                        <input type="time" value={h.open || ''} onChange={e => { const n = [...hours]; n[i].open = e.target.value; setHours(n); }} className="bg-white border-2 border-slate-100 px-4 py-2.5 rounded-xl text-xs font-black outline-none focus:border-brand-blue shadow-inner w-full" />
                        <span className="text-slate-300 font-black">—</span>
                        <input type="time" value={h.close || ''} onChange={e => { const n = [...hours]; n[i].close = e.target.value; setHours(n); }} className="bg-white border-2 border-slate-100 px-4 py-2.5 rounded-xl text-xs font-black outline-none focus:border-brand-blue shadow-inner w-full" />
                      </div>
                      <div className="md:col-span-4">
                        <input type="text" placeholder="Catatan Operasional..." value={h.note || ''} onChange={e => { const n = [...hours]; n[i].note = e.target.value; setHours(n); }} className="w-full bg-white border-2 border-slate-100 px-5 py-2.5 rounded-xl text-xs font-bold italic outline-none focus:border-brand-blue shadow-inner" />
                      </div>
                      <div className="md:col-span-2 flex justify-end">
                        <button 
                          onClick={() => { const n = [...hours]; n[i].is_active = !n[i].is_active; setHours(n); }}
                          className={`px-6 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all italic border shadow-sm ${h.is_active ? 'bg-brand-soft-green text-brand-green border-brand-green/20' : 'bg-slate-100 text-slate-400 border-slate-200'}`}
                        >
                          {h.is_active ? 'Open' : 'Closed'}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'faq' && (
              <div className="space-y-8">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 bg-white p-8 rounded-[2.5rem] border border-brand-blue/10 shadow-sm">
                  <div className="space-y-1">
                    <h2 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">Frequenty Asked Questions</h2>
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Manage conversational intelligence context</p>
                  </div>
                  <div className="flex flex-1 max-w-md mx-4 relative">
                    <input 
                      type="text" 
                      placeholder="Cari FAQ..." 
                      value={faqSearchQuery}
                      onChange={(e) => setFaqSearchQuery(e.target.value)}
                      className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-3 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner text-sm"
                    />
                  </div>
                  <button onClick={() => { setFaqForm({ question: '', answer: '', category: 'umum', is_active: true }); setShowFaqForm(true); }} className="bg-brand-blue text-white px-8 py-4 rounded-2xl transition-all font-black uppercase tracking-[0.2em] flex items-center gap-3 text-[10px] shadow-xl hover:bg-slate-900 hover:-translate-y-1 active:scale-95 italic border border-white/20 shrink-0">
                    <Plus size={18} strokeWidth={3} /> TAMBAH FAQ
                  </button>
                </div>
                <div className="grid grid-cols-1 gap-6 pb-20">
                  {faqs.filter(f => 
                    f.question.toLowerCase().includes(faqSearchQuery.toLowerCase()) || 
                    f.answer.toLowerCase().includes(faqSearchQuery.toLowerCase())
                  ).map(f => (
                    <div key={f.id} className="bg-white rounded-[3rem] border-2 border-slate-100 shadow-xl p-10 group hover:border-brand-blue transition-all relative overflow-hidden">
                      <div className="flex items-start justify-between mb-8 relative z-10">
                        <div className="space-y-6 flex-1">
                          <span className="px-5 py-2 bg-brand-soft-blue/30 text-brand-blue rounded-xl text-[10px] font-black uppercase tracking-[0.2em] border border-brand-blue/10 italic shrink-0">Layanan</span>
                          <h3 className="font-black text-slate-900 text-2xl uppercase tracking-tighter italic leading-tight">{f.question}</h3>
                          <p className="text-base text-slate-500 font-bold leading-relaxed italic opacity-80">{f.answer}</p>
                        </div>
                        <div className="flex gap-3 opacity-0 group-hover:opacity-100 transition-all shrink-0">
                          <button onClick={() => { setFaqForm(f); setShowFaqForm(true); }} className="p-4 bg-slate-50 text-slate-400 hover:text-brand-blue hover:bg-white rounded-2xl transition-all shadow-sm border border-slate-100"><Pencil size={18} /></button>
                          <button onClick={() => handleDeleteFaq(f.id)} className="p-4 bg-red-50 text-slate-400 hover:text-brand-red hover:bg-white rounded-2xl transition-all shadow-sm border border-red-100"><Trash2 size={18} /></button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </main>
      </div>

      {/* Modals */}
      {editingSection && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-[100] flex items-center justify-center p-6">
          <div className="bg-white rounded-[3rem] shadow-2xl w-full max-w-2xl overflow-hidden animate-in zoom-in duration-300">
            <div className="p-8 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <h3 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">Edit Section Structure</h3>
              <button onClick={() => setEditingSection(null)} className="p-2 hover:bg-slate-200 rounded-full transition-colors"><X size={20} /></button>
            </div>
            <form onSubmit={handleUpdateSection} className="p-10 space-y-8">
              <div className="grid grid-cols-1 gap-6">
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">Display Title</label>
                  <input 
                    type="text" 
                    value={editingSection.title} 
                    onChange={e => setEditingSection({...editingSection, title: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner"
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">Description Preview</label>
                  <textarea 
                    rows={4}
                    value={editingSection.subtitle} 
                    onChange={e => setEditingSection({...editingSection, subtitle: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner resize-none"
                  />
                </div>
              </div>
              <div className="flex gap-4 pt-4">
                <button type="submit" className="flex-1 bg-brand-blue text-white py-5 rounded-2xl font-black uppercase tracking-[0.2em] shadow-xl shadow-brand-blue/20 hover:bg-slate-900 transition-all flex items-center justify-center gap-3 italic border border-white/20">
                  <Save size={18} strokeWidth={3} /> Save Configuration
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showServiceForm && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-[100] flex items-center justify-center p-6">
          <div className="bg-white rounded-[3rem] shadow-2xl w-full max-w-2xl overflow-hidden animate-in zoom-in duration-300">
            <div className="p-8 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <h3 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">Layanan & Fitur</h3>
              <button onClick={() => setShowServiceForm(false)} className="p-2 hover:bg-slate-200 rounded-full transition-colors"><X size={20} /></button>
            </div>
            <form onSubmit={handleSaveService} className="p-10 space-y-8">
              <div className="grid grid-cols-1 gap-6">
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">Nama Layanan</label>
                  <input 
                    type="text" 
                    value={serviceForm.title} 
                    onChange={e => setServiceForm({...serviceForm, title: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">Kategori</label>
                  <select 
                    value={serviceForm.category} 
                    onChange={e => setServiceForm({...serviceForm, category: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner"
                  >
                    <option value="digital">Digital</option>
                    <option value="clinical">Clinical</option>
                    <option value="biro">Biro</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">Deskripsi</label>
                  <textarea 
                    rows={4}
                    value={serviceForm.description} 
                    onChange={e => setServiceForm({...serviceForm, description: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner resize-none"
                    required
                  />
                </div>
              </div>
              <div className="flex gap-4 pt-4">
                <button type="submit" className="flex-1 bg-brand-blue text-white py-5 rounded-2xl font-black uppercase tracking-[0.2em] shadow-xl shadow-brand-blue/20 hover:bg-slate-900 transition-all flex items-center justify-center gap-3 italic border border-white/20">
                  <Save size={18} strokeWidth={3} /> Simpan Layanan
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showFaqForm && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-[100] flex items-center justify-center p-6">
          <div className="bg-white rounded-[3rem] shadow-2xl w-full max-w-2xl overflow-hidden animate-in zoom-in duration-300">
            <div className="p-8 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <h3 className="text-xl font-black text-slate-900 uppercase italic tracking-tight">FAQ CONFIGURATION</h3>
              <button onClick={() => setShowFaqForm(false)} className="p-2 hover:bg-slate-200 rounded-full transition-colors"><X size={20} /></button>
            </div>
            <form onSubmit={handleSaveFaq} className="p-10 space-y-8">
              <div className="grid grid-cols-1 gap-6">
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">PERTANYAAN</label>
                  <input 
                    type="text" 
                    value={faqForm.question} 
                    onChange={e => setFaqForm({...faqForm, question: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-brand-blue uppercase tracking-widest ml-2">JAWABAN</label>
                  <textarea 
                    rows={4}
                    value={faqForm.answer} 
                    onChange={e => setFaqForm({...faqForm, answer: e.target.value})}
                    className="w-full bg-slate-50 border-2 border-slate-100 px-6 py-4 rounded-2xl font-bold italic focus:border-brand-blue outline-none transition-all shadow-inner resize-none"
                    required
                  />
                </div>
              </div>
              <div className="flex gap-4 pt-4">
                <button type="submit" className="flex-1 bg-brand-blue text-white py-5 rounded-2xl font-black uppercase tracking-[0.2em] shadow-xl shadow-brand-blue/20 hover:bg-slate-900 transition-all flex items-center justify-center gap-3 italic border border-white/20">
                  <Save size={18} strokeWidth={3} /> SIMPAN FAQ
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminLanding;
