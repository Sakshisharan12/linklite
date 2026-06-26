import React from "react";
import { useNavigate } from "react-router-dom";
import { Link2 } from "lucide-react";

export const NotFound: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 px-4 transition-colors duration-200">
      <div className="max-w-md w-full text-center space-y-6">
        <div className="inline-flex p-4 bg-indigo-50 dark:bg-indigo-950/20 text-indigo-650 dark:text-indigo-400 rounded-full mb-2">
          <Link2 className="w-12 h-12" />
        </div>
        
        <div className="space-y-2">
          <h1 className="text-4xl font-extrabold text-slate-900 dark:text-white tracking-tight">404</h1>
          <h2 className="text-lg font-bold text-slate-800 dark:text-slate-200">Page Not Found</h2>
          <p className="text-slate-500 text-sm max-w-xs mx-auto">
            The link you followed is invalid or the page does not exist.
          </p>
        </div>

        <button
          onClick={() => navigate("/")}
          className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-semibold shadow-md shadow-indigo-600/10 transition"
        >
          Go to Dashboard
        </button>
      </div>
    </div>
  );
};
