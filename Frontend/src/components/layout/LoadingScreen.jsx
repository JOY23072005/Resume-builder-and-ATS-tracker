import BrandMark from "../ui/BrandMark";

export default function LoadingScreen({ label = "Loading your workspace" }) {
  return (
    <div className="flex flex-1 items-center justify-center py-24">
      <div className="flex flex-col items-center gap-5">
        <BrandMark compact />
        <div className="flex items-center gap-2 text-xs font-semibold text-muted-foreground">
          <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
          {label}
        </div>
      </div>
    </div>
  );
}
