import React, { useEffect, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { api } from "../services/api";
import { useTheme } from "../context/ThemeContext";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  Legend
} from "recharts";
import {
  ArrowLeft,
  Calendar,
  Lock,
  Clock,
  Copy,
  Check,
  ExternalLink,
  Loader2,
  QrCode,
  Download,
  AlertCircle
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

interface AnalyticsItem {
  name: string;
  value: number;
}

interface ClickHistoryItem {
  date: string;
  clicks: number;
}

interface AnalyticsResponse {
  total_clicks: number;
  clicks_over_time: ClickHistoryItem[];
  browsers: AnalyticsItem[];
  os: AnalyticsItem[];
  devices: AnalyticsItem[];
  countries: AnalyticsItem[];
  referrers: AnalyticsItem[];
}

export const LinkDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { theme } = useTheme();

  // State Management
  const [link, setLink] = useState<ShortLink | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const [showQr, setShowQr] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch link metadata and analytics
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [linkRes, analyticsRes] = await Promise.all([
          api.get<ShortLink>(`/links/${id}`),
          api.get<AnalyticsResponse>(`/analytics/${id}`),
        ]);
        setLink(linkRes.data);
        setAnalytics(analyticsRes.data);
      } catch (err: any) {
        console.error("Error loading analytics data:", err);
        setError("Failed to load details. The URL may have been deleted or is inaccessible.");
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  // Copy to clipboard helper
  const handleCopy = () => {
    if (!link) return;
    const text = link.short_url;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text)
        .then(() => {
          setCopied(true);
          setTimeout(() => setCopied(false), 2050);
        })
        .catch((err) => {
          console.error("Clipboard copy failed, using fallback:", err);
          fallbackCopy(text);
        });
    } else {
      fallbackCopy(text);
    }
  };

  const fallbackCopy = (text: string) => {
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
      setCopied(true);
      setTimeout(() => setCopied(false), 2050);
    } catch (err) {
      console.error("Fallback copy failed:", err);
    }
    document.body.removeChild(textArea);
  };

  // Format date utility
  const formatDate = (isoString: string | null) => {
    if (!isoString) return "Never";
    return new Date(isoString).toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="text-center space-y-3">
          <Loader2 className="w-10 h-10 text-indigo-500 animate-spin mx-auto" />
          <p className="text-slate-500 text-sm">Aggregating redirect metrics...</p>
        </div>
      </div>
    );
  }

  if (error || !link || !analytics) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 p-4">
        <div className="max-w-md w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-8 text-center shadow-lg">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-slate-800 dark:text-white mb-2">Error Loading Link</h2>
          <p className="text-slate-500 text-sm mb-6">{error}</p>
          <button
            onClick={() => navigate("/")}
            className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-medium transition"
          >
            Go to Dashboard
          </button>
        </div>
      </div>
    );
  }

  // Theme-specific chart colors
  const chartStroke = theme === "dark" ? "#818cf8" : "#4f46e5";
  const gridColor = theme === "dark" ? "#1e293b" : "#e2e8f0";

  // Pie chart colors
  const COLORS = ["#4f46e5", "#ec4899", "#10b981", "#f59e0b", "#3b82f6", "#8b5cf6"];

  const qrCodeUrl = `https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(
    link.short_url
  )}`;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-800 dark:text-slate-100 transition-colors duration-200">
      <main className="max-w-5xl mx-auto px-4 py-8">
        {/* Back Link */}
        <Link
          to="/"
          className="inline-flex items-center space-x-1.5 text-sm font-semibold text-slate-500 hover:text-indigo-600 dark:hover:text-indigo-400 transition mb-6"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </Link>

        {/* Link Information Header */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm mb-8">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2 max-w-2xl">
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                {link.custom_alias ? `/${link.custom_alias}` : `/${link.short_code}`}
              </h1>
              <p className="text-slate-450 dark:text-slate-450 text-xs font-mono truncate">
                Target URL:{" "}
                <a
                  href={link.original_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-indigo-600 dark:text-indigo-450 hover:underline inline-flex items-center space-x-1"
                >
                  <span className="truncate">{link.original_url}</span>
                  <ExternalLink className="w-3.5 h-3.5 flex-shrink-0" />
                </a>
              </p>
            </div>

            <div className="flex items-center space-x-3">
              <button
                onClick={() => setShowQr(!showQr)}
                className="px-4 py-2 border border-slate-200 dark:border-slate-800 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-850 text-slate-650 dark:text-slate-300 font-semibold flex items-center space-x-2 text-sm transition"
              >
                <QrCode className="w-4.5 h-4.5" />
                <span>QR Code</span>
              </button>

              <button
                onClick={handleCopy}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg shadow-md shadow-indigo-600/10 font-semibold flex items-center space-x-2 text-sm transition"
              >
                {copied ? <Check className="w-4.5 h-4.5" /> : <Copy className="w-4.5 h-4.5" />}
                <span>{copied ? "Copied" : "Copy Link"}</span>
              </button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-4 mt-6 pt-6 border-t border-slate-100 dark:border-slate-850 text-slate-500 dark:text-slate-400 text-xs font-medium">
            <span className="flex items-center space-x-1">
              <Calendar className="w-4 h-4 text-slate-400" />
              <span>Created on {formatDate(link.created_at)}</span>
            </span>
            {link.is_password_protected && (
              <span className="flex items-center space-x-1 text-amber-500">
                <Lock className="w-4 h-4" />
                <span>Password Protected</span>
              </span>
            )}
            {link.expires_at && (
              <span className="flex items-center space-x-1">
                <Clock className="w-4 h-4 text-slate-400" />
                <span>Expires on {formatDate(link.expires_at)}</span>
              </span>
            )}
          </div>
        </div>

        {/* QR Code Drawer Modal */}
        {showQr && (
          <div className="fixed inset-0 z-50 bg-slate-950/40 backdrop-blur-sm flex items-center justify-center p-4">
            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 w-full max-w-sm rounded-2xl p-6 shadow-2xl relative text-center">
              <h3 className="font-bold text-lg mb-4 text-slate-800 dark:text-white">QR Redirection Code</h3>
              <div className="bg-white p-3 inline-block rounded-xl border border-slate-100 mb-4">
                <img src={qrCodeUrl} alt="Link QR code" className="w-48 h-48" />
              </div>
              <p className="text-xs text-slate-450 mb-6 font-mono break-all">{link.short_url}</p>
              
              <div className="flex space-x-2">
                <a
                  href={qrCodeUrl}
                  download="qr-code.png"
                  target="_blank"
                  rel="noreferrer"
                  className="flex-grow bg-indigo-650 hover:bg-indigo-600 text-white text-sm font-semibold py-2.5 rounded-lg flex items-center justify-center space-x-1.5 transition"
                >
                  <Download className="w-4 h-4" />
                  <span>Download Code</span>
                </a>
                <button
                  onClick={() => setShowQr(false)}
                  className="px-4 py-2.5 border border-slate-200 dark:border-slate-800 text-slate-650 dark:text-slate-350 text-sm font-semibold rounded-lg hover:bg-slate-50 dark:hover:bg-slate-850 transition"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Core Click Metrics Highlight Card */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm mb-8 text-center md:text-left">
          <p className="text-slate-550 dark:text-slate-400 text-xs font-semibold uppercase tracking-wider mb-1">
            Accumulated Redirect Hits
          </p>
          <p className="text-4xl font-extrabold text-indigo-600 dark:text-indigo-400">{analytics.total_clicks}</p>
        </div>

        {analytics.total_clicks === 0 ? (
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl py-20 text-center shadow-sm">
            <AlertCircle className="w-12 h-12 text-slate-400 mx-auto mb-3" />
            <h3 className="font-bold text-slate-700 dark:text-white text-lg">No Clicks Logged Yet</h3>
            <p className="text-slate-500 text-sm max-w-sm mx-auto mt-1">
              Share your link! Redirection analytics (countries, devices, operating systems) will update dynamically here as soon as someone clicks the link.
            </p>
          </div>
        ) : (
          <div className="space-y-8">
            {/* Click History Timeline Area Chart */}
            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm">
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-550 dark:text-slate-450 mb-6">
                Click Frequency History (Last 30 Days)
              </h3>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={analytics.clicks_over_time}>
                    <defs>
                      <linearGradient id="colorClicks" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor={chartStroke} stopOpacity={0.2} />
                        <stop offset="95%" stopColor={chartStroke} stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                    <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} tickLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} allowDecimals={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: theme === "dark" ? "#0f172a" : "#ffffff",
                        borderColor: theme === "dark" ? "#334155" : "#cbd5e1",
                        color: theme === "dark" ? "#f8fafc" : "#0f172a",
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="clicks"
                      stroke={chartStroke}
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#colorClicks)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Aggregated Breakdowns Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Countries Bar Chart */}
              <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-550 dark:text-slate-450 mb-6">
                  Top Click Countries
                </h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.countries} layout="vertical" margin={{ left: 10, right: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke={gridColor} horizontal={false} />
                      <XAxis type="number" stroke="#94a3b8" fontSize={11} tickLine={false} />
                      <YAxis type="category" dataKey="name" stroke="#94a3b8" fontSize={11} tickLine={false} width={80} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: theme === "dark" ? "#0f172a" : "#ffffff",
                          borderColor: theme === "dark" ? "#334155" : "#cbd5e1",
                          color: theme === "dark" ? "#f8fafc" : "#0f172a",
                        }}
                      />
                      <Bar dataKey="value" fill="#4f46e5" radius={[0, 4, 4, 0]}>
                        {analytics.countries.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Referrers Bar Chart */}
              <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-550 dark:text-slate-450 mb-6">
                  Top Referrers
                </h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.referrers} layout="vertical" margin={{ left: 10, right: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke={gridColor} horizontal={false} />
                      <XAxis type="number" stroke="#94a3b8" fontSize={11} tickLine={false} />
                      <YAxis type="category" dataKey="name" stroke="#94a3b8" fontSize={11} tickLine={false} width={100} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: theme === "dark" ? "#0f172a" : "#ffffff",
                          borderColor: theme === "dark" ? "#334155" : "#cbd5e1",
                          color: theme === "dark" ? "#f8fafc" : "#0f172a",
                        }}
                      />
                      <Bar dataKey="value" fill="#ec4899" radius={[0, 4, 4, 0]}>
                        {analytics.referrers.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[(index + 1) % COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Devices Pie Chart */}
              <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-550 dark:text-slate-450 mb-6">
                  Device Categories
                </h3>
                <div className="h-64 flex items-center justify-center">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={analytics.devices}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={80}
                        paddingAngle={5}
                        dataKey="value"
                      >
                        {analytics.devices.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: theme === "dark" ? "#0f172a" : "#ffffff",
                          borderColor: theme === "dark" ? "#334155" : "#cbd5e1",
                          color: theme === "dark" ? "#f8fafc" : "#0f172a",
                        }}
                      />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Browser Breakdown Pie Chart */}
              <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-850 rounded-2xl p-6 shadow-sm">
                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-550 dark:text-slate-450 mb-6">
                  Browser Families
                </h3>
                <div className="h-64 flex items-center justify-center">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={analytics.browsers}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={80}
                        paddingAngle={5}
                        dataKey="value"
                      >
                        {analytics.browsers.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[(index + 2) % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: theme === "dark" ? "#0f172a" : "#ffffff",
                          borderColor: theme === "dark" ? "#334155" : "#cbd5e1",
                          color: theme === "dark" ? "#f8fafc" : "#0f172a",
                        }}
                      />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};
