import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { API_BASE_URL, api } from "../services/api";
import { Lock, Loader2, AlertCircle } from "lucide-react";

export const UnlockLink: React.FC = () => {
  const { shortCode } = useParams<{ shortCode: string }>();
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isUnlocking, setIsUnlocking] = useState(false);

  const handleUnlock = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsUnlocking(true);

    try {
      // 1. Submit password to unlock endpoint
      const res = await api.post<{ access_token: string }>(`/links/${shortCode}/unlock`, {
        password,
      });

      const singleUseToken = res.data.access_token;

      // 2. Perform direct browser redirection to the backend redirect handler
      // e.g. http://localhost:8000/r/{shortCode}?token={token}
      const backendRedirectBase = API_BASE_URL.replace("/api/v1", "");
      window.location.href = `${backendRedirectBase}/r/${shortCode}?token=${singleUseToken}`;
    } catch (err: any) {
      setError(err.response?.data?.detail || "Incorrect password. Access denied.");
      setIsUnlocking(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900 bg-gradient-to-br from-slate-950 via-slate-900 to-indigo-950 p-4">
      {/* Ambient background glows */}
      <div className="absolute top-1/3 left-1/2 -translate-x-1/2 w-64 h-64 bg-amber-500/10 rounded-full blur-3xl -z-10 pointer-events-none"></div>

      <div className="w-full max-w-md backdrop-blur-xl bg-slate-900/60 border border-slate-800 rounded-2xl shadow-2xl p-8">
        <div className="flex flex-col items-center mb-8">
          <div className="p-3 bg-amber-500 rounded-xl shadow-lg shadow-amber-500/30 text-white mb-3">
            <Lock className="w-8 h-8" />
          </div>
          <h1 className="text-xl font-bold text-white tracking-wide">Locked Link</h1>
          <p className="text-slate-400 text-sm mt-1">This LinkLite URL requires a password to redirect</p>
        </div>

        {error && (
          <div className="mb-6 p-4 rounded-lg bg-red-950/40 border border-red-800/60 text-red-200 text-sm flex items-start space-x-2">
            <AlertCircle className="w-5 h-5 flex-shrink-0 text-red-400" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleUnlock} className="space-y-5">
          <div>
            <label className="block text-xs font-semibold text-slate-350 uppercase tracking-wider mb-2">
              Enter Password
            </label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-500">
                <Lock className="w-5 h-5" />
              </span>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password"
                className="w-full bg-slate-950/60 border border-slate-800 rounded-lg py-2.5 pl-10 pr-4 text-white placeholder-slate-555 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent transition"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isUnlocking}
            className="w-full bg-amber-550 hover:bg-amber-500 disabled:bg-amber-600 text-slate-950 font-bold rounded-lg py-2.5 px-4 shadow-lg shadow-amber-550/20 flex items-center justify-center space-x-2 transition"
          >
            {isUnlocking ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Redirecting...</span>
              </>
            ) : (
              <span>Unlock & Redirect</span>
            )}
          </button>
        </form>
      </div>
    </div>
  );
};
