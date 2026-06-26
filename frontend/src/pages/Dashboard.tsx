import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { api } from "../services/api";
import {
  Link2,
  Search,
  Plus,
  Copy,
  Check,
  BarChart2,
  Trash2,
  Clock,
  Lock,
  ChevronDown,
  ChevronUp,
  LogOut,
  Sun,
  Moon,
  ExternalLink,
  Loader2,
  Calendar,
  Settings,
  QrCode,
  Download
} from "lucide-react";

interface ShortLink {
  id: string;
  original_url: string;
  short_code: string;
  custom_alias: string | null;
  expires_at: string | null;
  is_active: boolean;
  created_at: string;
  is_password_protected: boolean;
  short_url: string;
}

export const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  // State Management
  const [links, setLinks] = useState<ShortLink[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [qrUrl, setQrUrl] = useState<string | null>(null);
  const [qrShortUrl, setQrShortUrl] = useState<string | null>(null);

  // Form State
  const [originalUrl, setOriginalUrl] = useState("");
  const [customAlias, setCustomAlias] = useState("");
  const [password, setPassword] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [isCreating, setIsCreating] = useState(false);
  const [newLink, setNewLink] = useState<ShortLink | null>(null);

  // Fetch user links
  const fetchLinks = async (searchQuery = "") => {
    try {
      const res = await api.get<ShortLink[]>("/links", {
        params: searchQuery ? { search: searchQuery } : undefined,
      });
      setLinks(res.data);
    } catch (err) {
      console.error("Error fetching links:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLinks(search);
  }, [search]);

  // Handle URL creation
  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setIsCreating(true);

    try {
      const payload: any = {
        original_url: originalUrl.trim(),
      };
      if (customAlias.trim()) payload.custom_alias = customAlias.trim();
      if (password) payload.password = password;
      if (expiresAt) {
        // Convert to ISO string with timezone
        payload.expires_at = new Date(expiresAt).toISOString();
      }

      const res = await api.post<ShortLink>("/links", payload);
      
      // Update local state by prepending the new link
      setLinks((prev) => [res.data, ...prev]);
      setNewLink(res.data);

      // Reset Form
      setOriginalUrl("");
      setCustomAlias("");
      setPassword("");
      setExpiresAt("");
      setShowAdvanced(false);
    } catch (err: any) {
      setFormError(err.response?.data?.detail || "Failed to create short link.");
      setNewLink(null);
    } finally {
      setIsCreating(false);
    }
  };

  // Handle URL deletion
  const handleDelete = async (id: string) => {
    if (!window.confirm("Are you sure you want to delete this link? This action is permanent.")) return;
    try {
      await api.delete(`/links/${id}`);
      setLinks((prev) => prev.filter((l) => l.id !== id));
    } catch (err) {
      console.error("Failed to delete link:", err);
    }
  };

  // Copy to clipboard helper
  const handleCopy = (id: string, text: string) => {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text)
        .then(() => {
          setCopiedId(id);
          setTimeout(() => setCopiedId(null), 2050);
        })
        .catch((err) => {
          console.error("Clipboard copy failed, using fallback:", err);
          fallbackCopy(id, text);
        });
    } else {
      fallbackCopy(id, text);
    }
  };

  const fallbackCopy = (id: string, text: string) => {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    textArea.style.top = "0";
    textArea.style.left = "0";
    textArea.style.position = "fixed";
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    try {
      document.execCommand("copy");
      setCopiedId(id);
      setTimeout(() => setCopiedId(null), 2050);
    } catch (err) {
      console.error("Fallback copy failed:", err);
    }
    document.body.removeChild(textArea);
  };

  // Format dates for UI display
  const formatDate = (isoString: string | null) => {
    if (!isoString) return "Never";
    const date = new Date(isoString);
    return date.toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  // Calculate simple dashboard aggregates
  const totalUrls = links.length;
  const passwordProtectedUrls = links.filter((l) => l.is_password_protected).length;
  const expiringUrls = links.filter((l) => l.expires_at !== null).length;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 transition-colors duration-200">
      {/* Top Navbar */}
      <nav className="sticky top-0 z-40 bg-white/85 dark:bg-slate-900/85 backdrop-blur-md border-b border-slate-200 dark:border-slate-800 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-2 text-indigo-600 dark:text-indigo-400 font-bold text-xl">
          <div className="p-1.5 bg-indigo-600 rounded-lg text-white">
            <Link2 className="w-5 h-5" />
          </div>
          <span className="tracking-wide">LinkLite</span>
        </div>

        <div className="flex items-center space-x-4">
          <span className="text-slate-600 dark:text-slate-300 text-sm hidden sm:inline-block">
            {user?.email}
          </span>
          
          <button
            onClick={toggleTheme}
            className="p-2 rounded-lg bg-slate-100 hover:bg-slate-200 dark:bg-slate-850 dark:hover:bg-slate-800 text-slate-600 dark:text-slate-300 transition"
            title="Toggle theme"
          >
            {theme === "light" ? <Moon className="w-5 h-5" /> : <Sun className="w-5 h-5" />}
          </button>
          
          <button
            onClick={logout}
            className="p-2 rounded-lg bg-red-50 hover:bg-red-100 dark:bg-red-950/20 dark:hover:bg-red-950/40 text-red-650 dark:text-red-400 flex items-center space-x-1 text-sm font-medium transition"
          >
            <LogOut className="w-4 h-4" />
            <span className="hidden sm:inline">Logout</span>
          </button>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Statistics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-xl p-6 shadow-sm">
            <h3 className="text-slate-500 dark:text-slate-400 text-sm font-semibold uppercase tracking-wider mb-2">
              Total Short Links
            </h3>
            <p className="text-3xl font-bold text-slate-800 dark:text-white">{totalUrls}</p>
          </div>
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-xl p-6 shadow-sm">
            <h3 className="text-slate-500 dark:text-slate-400 text-sm font-semibold uppercase tracking-wider mb-2">
              Password Protected
            </h3>
            <p className="text-3xl font-bold text-indigo-600 dark:text-indigo-400">{passwordProtectedUrls}</p>
          </div>
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-xl p-6 shadow-sm">
            <h3 className="text-slate-500 dark:text-slate-400 text-sm font-semibold uppercase tracking-wider mb-2">
              Expiring Links
            </h3>
            <p className="text-3xl font-bold text-pink-600 dark:text-pink-400">{expiringUrls}</p>
          </div>
        </div>

        {/* Link Creation Sleek Card */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-md mb-8">
          <h2 className="text-lg font-bold text-slate-800 dark:text-white mb-4 flex items-center space-x-2">
            <Plus className="w-5 h-5 text-indigo-500" />
            <span>Shorten a new link</span>
          </h2>

          {formError && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 dark:bg-red-950/20 border border-red-200 dark:border-red-900 text-red-650 dark:text-red-300 text-sm">
              {formError}
            </div>
          )}

          <form onSubmit={handleCreate} className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-3">
              <div className="relative flex-grow">
                <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-400">
                  <Link2 className="w-5 h-5" />
                </span>
                <input
                  type="url"
                  required
                  value={originalUrl}
                  onChange={(e) => {
                    setOriginalUrl(e.target.value);
                    if (newLink) setNewLink(null);
                  }}
                  placeholder="Paste your long URL here (e.g. https://google.com/search?q=query)"
                  className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg py-3 pl-10 pr-4 text-slate-800 dark:text-white placeholder-slate-450 dark:placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
                />
              </div>
              
              <button
                type="submit"
                disabled={isCreating}
                className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-indigo-650 text-white font-medium rounded-lg px-6 py-3 flex items-center justify-center space-x-2 shadow-lg shadow-indigo-600/10 transition flex-shrink-0"
              >
                {isCreating ? <Loader2 className="w-5 h-5 animate-spin" /> : <Plus className="w-5 h-5" />}
                <span>{isCreating ? "Shortening..." : "Shorten"}</span>
              </button>
            </div>

            {/* Accordion toggler for advanced settings */}
            <button
              type="button"
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="text-xs text-indigo-500 dark:text-indigo-400 font-semibold uppercase tracking-wider flex items-center space-x-1.5 focus:outline-none py-1"
            >
              <Settings className="w-4 h-4" />
              <span>Advanced Options</span>
              {showAdvanced ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>

            {showAdvanced && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 border-t border-slate-100 dark:border-slate-850">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-2">
                    Custom Alias (Optional)
                  </label>
                  <input
                    type="text"
                    value={customAlias}
                    onChange={(e) => setCustomAlias(e.target.value)}
                    placeholder="my-promo-alias"
                    className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg py-2.5 px-4 text-slate-800 dark:text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
                  />
                </div>
                
                <div>
                  <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-2">
                    Access Password (Optional)
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-400">
                      <Lock className="w-4 h-4" />
                    </span>
                    <input
                      type="password"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="UnlockPassword"
                      className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg py-2.5 pl-9 pr-4 text-slate-800 dark:text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-2">
                    Expiration Date (Optional)
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-400">
                      <Calendar className="w-4 h-4" />
                    </span>
                    <input
                      type="datetime-local"
                      value={expiresAt}
                      onChange={(e) => setExpiresAt(e.target.value)}
                      className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg py-2.5 pl-9 pr-4 text-slate-800 dark:text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
                    />
                  </div>
                </div>
              </div>
            )}
          </form>

          {newLink && (
            <div className="mt-6 p-6 rounded-2xl bg-indigo-50/50 dark:bg-indigo-955/20 border border-indigo-100 dark:border-indigo-900/60 shadow-inner flex flex-col md:flex-row items-center justify-between gap-4">
              <div className="flex-grow">
                <span className="text-xs font-semibold text-indigo-500 uppercase tracking-wider block mb-1">
                  URL Successfully Shortened!
                </span>
                <a
                  href={newLink.short_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-lg md:text-xl font-bold text-indigo-650 dark:text-indigo-400 hover:underline break-all"
                >
                  {newLink.short_url}
                </a>
                <span className="text-xs text-slate-400 dark:text-slate-500 block mt-1 truncate max-w-md">
                  Redirects to: {newLink.original_url}
                </span>
              </div>
              <div className="flex items-center space-x-2 w-full md:w-auto justify-end">
                <button
                  onClick={() => handleCopy("new-link-copy", newLink.short_url)}
                  className="bg-indigo-600 hover:bg-indigo-500 text-white font-medium px-4 py-2.5 rounded-xl shadow-md flex items-center space-x-1.5 transition text-sm w-full md:w-auto justify-center"
                >
                  {copiedId === "new-link-copy" ? (
                    <>
                      <Check className="w-4 h-4" />
                      <span>Copied!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-4 h-4" />
                      <span>Copy URL</span>
                    </>
                  )}
                </button>
                <button
                  onClick={() => {
                    const url = `https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(newLink.short_url)}`;
                    setQrUrl(url);
                    setQrShortUrl(newLink.short_url);
                  }}
                  className="bg-slate-100 hover:bg-slate-200 dark:bg-slate-850 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-350 font-medium px-4 py-2.5 rounded-xl flex items-center space-x-1.5 transition text-sm w-full md:w-auto justify-center"
                  title="Generate QR Code"
                >
                  <QrCode className="w-4 h-4" />
                  <span>QR Code</span>
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Links listing and Search panel */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl shadow-sm overflow-hidden">
          <div className="p-6 border-b border-slate-200 dark:border-slate-850 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <h2 className="text-lg font-bold text-slate-800 dark:text-white">Your URL Mappings</h2>
            
            {/* Search Input */}
            <div className="relative w-full md:max-w-xs">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-slate-400">
                <Search className="w-4 h-4" />
              </span>
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search codes, aliases, URLs..."
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg py-2 pl-9 pr-4 text-slate-800 dark:text-white placeholder-slate-500 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
              />
            </div>
          </div>

          {loading ? (
            <div className="py-20 flex flex-col items-center justify-center space-y-3">
              <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
              <p className="text-slate-500 text-sm">Fetching link database...</p>
            </div>
          ) : links.length === 0 ? (
            <div className="py-20 text-center">
              <p className="text-slate-450 dark:text-slate-500 mb-2">No short links found matching your query.</p>
              {search && (
                <button
                  onClick={() => setSearch("")}
                  className="text-sm font-semibold text-indigo-600 dark:text-indigo-400"
                >
                  Clear search filters
                </button>
              )}
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-100 dark:border-slate-850 text-slate-500 dark:text-slate-400 text-xs font-semibold uppercase tracking-wider">
                    <th className="py-4 px-6">Original Link</th>
                    <th className="py-4 px-6">Short URL</th>
                    <th className="py-4 px-6">Access controls</th>
                    <th className="py-4 px-6">Created On</th>
                    <th className="py-4 px-6 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-150 dark:divide-slate-850 text-sm">
                  {links.map((link) => (
                    <tr
                      key={link.id}
                      className="hover:bg-slate-50/50 dark:hover:bg-slate-950/20 text-slate-700 dark:text-slate-300 transition"
                    >
                      <td className="py-4 px-6 max-w-xs truncate">
                        <a
                          href={link.original_url}
                          target="_blank"
                          rel="noreferrer"
                          className="hover:text-indigo-600 dark:hover:text-indigo-400 hover:underline flex items-center space-x-1.5"
                        >
                          <span className="truncate">{link.original_url}</span>
                          <ExternalLink className="w-3.5 h-3.5 flex-shrink-0" />
                        </a>
                      </td>
                      <td className="py-4 px-6 font-mono text-indigo-650 dark:text-indigo-400 font-medium">
                        <div className="flex items-center space-x-2">
                          <span className="truncate">{link.short_url}</span>
                          <button
                            onClick={() => handleCopy(link.id, link.short_url)}
                            className="p-1 rounded hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-400 hover:text-slate-650 dark:hover:text-slate-300 transition"
                            title="Copy link"
                          >
                            {copiedId === link.id ? (
                              <Check className="w-4 h-4 text-green-500" />
                            ) : (
                              <Copy className="w-4 h-4" />
                            )}
                          </button>
                          <button
                            onClick={() => {
                              const url = `https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(link.short_url)}`;
                              setQrUrl(url);
                              setQrShortUrl(link.short_url);
                            }}
                            className="p-1 rounded hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-400 hover:text-slate-650 dark:hover:text-slate-300 transition"
                            title="Generate QR Code"
                          >
                            <QrCode className="w-4 h-4" />
                          </button>
                        </div>
                      </td>
                      <td className="py-4 px-6">
                        <div className="flex items-center space-x-3 text-slate-400">
                          {link.is_password_protected ? (
                            <span className="text-amber-500 flex items-center space-x-1" title="Password protected">
                              <Lock className="w-4 h-4" />
                              <span className="text-xs font-semibold">Protected</span>
                            </span>
                          ) : (
                            <span className="text-xs">None</span>
                          )}
                          {link.expires_at && (
                            <span
                              className="flex items-center space-x-1 text-slate-400 text-xs"
                              title={`Expires on: ${formatDate(link.expires_at)}`}
                            >
                              <Clock className="w-4 h-4" />
                              <span className="hidden lg:inline">{formatDate(link.expires_at)}</span>
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-4 px-6 text-xs text-slate-500 dark:text-slate-400">
                        {formatDate(link.created_at)}
                      </td>
                      <td className="py-4 px-6 text-right">
                        <div className="flex items-center justify-end space-x-2">
                          <Link
                            to={`/links/${link.id}`}
                            className="p-2 bg-indigo-50 hover:bg-indigo-100 dark:bg-indigo-950/20 dark:hover:bg-indigo-950/40 text-indigo-600 dark:text-indigo-400 rounded-lg flex items-center space-x-1.5 text-xs font-semibold transition"
                            title="Analytics Dashboard"
                          >
                            <BarChart2 className="w-4 h-4" />
                            <span>Stats</span>
                          </Link>
                          
                          <button
                            onClick={() => handleDelete(link.id)}
                            className="p-2 hover:bg-red-50 dark:hover:bg-red-950/20 text-red-500 hover:text-red-750 dark:hover:text-red-400 rounded-lg transition"
                            title="Delete Short Link"
                          >
                            <Trash2 className="w-4.5 h-4.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>

      {/* QR Code Drawer Modal */}
      {qrUrl && (
        <div className="fixed inset-0 z-50 bg-slate-950/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 w-full max-w-sm rounded-2xl p-6 shadow-2xl relative text-center">
            <h3 className="font-bold text-lg mb-4 text-slate-800 dark:text-white">QR Redirection Code</h3>
            <div className="bg-white p-3 inline-block rounded-xl border border-slate-100 mb-4">
              <img src={qrUrl} alt="Link QR code" className="w-48 h-48" />
            </div>
            <p className="text-xs text-slate-450 mb-6 font-mono break-all">{qrShortUrl}</p>
            
            <div className="flex space-x-2">
              <a
                href={qrUrl}
                download="qr-code.png"
                target="_blank"
                rel="noreferrer"
                className="flex-grow bg-indigo-650 hover:bg-indigo-600 text-white text-sm font-semibold py-2.5 rounded-lg flex items-center justify-center space-x-1.5 transition"
              >
                <Download className="w-4 h-4" />
                <span>Download Code</span>
              </a>
              <button
                onClick={() => setQrUrl(null)}
                className="px-4 py-2.5 border border-slate-200 dark:border-slate-800 text-slate-650 dark:text-slate-350 text-sm font-semibold rounded-lg hover:bg-slate-50 dark:hover:bg-slate-850 transition"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
