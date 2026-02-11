interface Props {
  theme: "light" | "dark";
  toggle: () => void;
}

export function ThemeToggle({ theme, toggle }: Props) {
  return (
    <button
      onClick={toggle}
      className="h-8 w-8 rounded-full border border-slate-600/80 flex items-center justify-center text-xs text-slate-200 hover:bg-slate-800/80"
      title="Toggle theme"
      type="button"
    >
      {theme === "dark" ? "☾" : "☼"}
    </button>
  );
}

