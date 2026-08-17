import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Leaf, Mail, Lock, User, Phone, Eye, EyeOff, ArrowRight } from "lucide-react";
import toast from "react-hot-toast";
import api from "../utils/api";

export default function Register() {
  const [form, setForm] = useState({
    name: "", email: "", phone: "", password: ""
  });
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e) => setForm((p) => ({ ...p, [e.target.name]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name || !form.email || !form.phone || !form.password) {
      toast.error("Please fill in all fields");
      return;
    }
    if (form.password.length < 6) {
      toast.error("Password must be at least 6 characters");
      return;
    }
    const phoneDigits = form.phone.replace(/\D/g, "");
    if (phoneDigits.length < 10) {
      toast.error("Enter a valid 10-digit phone number");
      return;
    }

    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("name", form.name.trim());
      fd.append("email", form.email.trim());
      fd.append("phone", form.phone.trim());
      fd.append("password", form.password);
      await api.post("/api/register", fd);
      toast.success("Account created! Please sign in.");
      navigate("/login");
    } catch (err) {
      console.error("Register error:", err);
      const detail = err.response?.data?.detail;
      if (!err.response) {
        toast.error("Cannot reach server. Is the backend running on port 8000?");
      } else if (typeof detail === "string") {
        toast.error(detail);
      } else if (Array.isArray(detail)) {
        // FastAPI validation error array
        toast.error(detail.map(d => d.msg).join(", "));
      } else {
        toast.error(`Error ${err.response.status}: ${JSON.stringify(detail)}`);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-leaf-pattern bg-stone-50 flex items-center justify-center p-4">
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-forest-100 rounded-full opacity-40 blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-earth-100 rounded-full opacity-30 blur-3xl" />
      </div>

      <div className="w-full max-w-md relative">
        <div className="text-center mb-8 animate-fade-up">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-forest-700 rounded-2xl shadow-glow mb-4">
            <Leaf className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl text-forest-900 mb-1">CDD</h1>
          <p className="text-stone-500 text-sm">Create your farmer account</p>
        </div>

        <div className="card animate-fade-up" style={{ animationDelay: "0.1s" }}>
          <h2 className="text-2xl text-stone-800 mb-1">Create account</h2>
          <p className="text-stone-500 text-sm mb-6">Start detecting crop diseases today</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-stone-700 mb-1.5">Full Name</label>
              <div className="relative">
                <User className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-400" />
                <input name="name" type="text" placeholder="Your full name" value={form.name} onChange={handleChange} className="input-field pl-10" />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-stone-700 mb-1.5">Email</label>
              <div className="relative">
                <Mail className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-400" />
                <input name="email" type="email" placeholder="you@example.com" value={form.email} onChange={handleChange} className="input-field pl-10" />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-stone-700 mb-1.5">Phone Number</label>
              <div className="relative">
                <Phone className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-400" />
                <input name="phone" type="tel" placeholder="9876543210" value={form.phone} onChange={handleChange} className="input-field pl-10" />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-stone-700 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-400" />
                <input
                  name="password" type={showPwd ? "text" : "password"} placeholder="Min. 6 characters"
                  value={form.password} onChange={handleChange} className="input-field pl-10 pr-10"
                />
                <button type="button" onClick={() => setShowPwd(!showPwd)} className="absolute right-3.5 top-1/2 -translate-y-1/2 text-stone-400 hover:text-stone-600">
                  {showPwd ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2 mt-2">
              {loading ? (
                <span className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <>Create account <ArrowRight className="w-4 h-4" /></>
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-stone-500">
            Already have an account?{" "}
            <Link to="/login" className="text-forest-700 font-medium hover:text-forest-900 transition-colors">Sign in</Link>
          </div>
        </div>
      </div>
    </div>
  );
}
