import { useEffect, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { MailCheck, RotateCcw } from "lucide-react";
import toast from "react-hot-toast";

import { sendVerificationOtp, verifyEmail } from "../services/auth.service";
import { useAuth } from "../context/AuthContext";
import AuthCard from "../components/cards/AuthCard";
import Button from "../components/Button";

export default function EmailVerify() {
  const location = useLocation();
  const navigate = useNavigate();
  const { setUser } = useAuth();

  const email = location.state?.email;
  const [otp, setOtp] = useState("");
  const [loading, setLoading] = useState(false);
  const [resending, setResending] = useState(false);
  const [cooldown, setCooldown] = useState(0);

  useEffect(() => {
    if (cooldown <= 0) return undefined;
    const timer = setTimeout(() => setCooldown((value) => value - 1), 1000);
    return () => clearTimeout(timer);
  }, [cooldown]);

  const handleVerify = async (event) => {
    event.preventDefault();
    if (otp.length !== 6) {
      toast.error("Enter the 6-digit code from your email.");
      return;
    }

    setLoading(true);
    try {
      const res = await verifyEmail({ email, otp });
      if (res?.data?.token) {
        localStorage.setItem("token", res.data.token);
      }
      setUser(res.data.user);
      navigate("/dashboard");
    } catch {
      // The service surfaces the error toast.
    } finally {
      setLoading(false);
    }
  };

  const handleResendOtp = async () => {
    if (resending || cooldown > 0) return;
    setResending(true);
    try {
      await sendVerificationOtp({ email });
      setCooldown(30);
    } catch {
      toast.error("We couldn't resend the code. Try again shortly.");
    } finally {
      setResending(false);
    }
  };

  if (!email) {
    return <Navigate to="/login" replace />;
  }

  return (
    <AuthCard
      eyebrow="One last step"
      title="Check your inbox."
      subtitle={`We sent a 6-digit code to ${email}. It expires in 10 minutes.`}
    >
      <div className="mb-6 flex items-center gap-3 rounded-2xl border border-border bg-surface/60 p-4">
        <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-primary/10 text-primary">
          <MailCheck size={18} />
        </span>
        <p className="text-[12px] leading-relaxed text-muted-foreground">
          Nothing yet? Check spam or promotions, then resend the code.
        </p>
      </div>

      <form onSubmit={handleVerify} className="space-y-4">
        <label className="block">
          <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
            Verification code
          </span>
          <input
            value={otp}
            onChange={(event) =>
              setOtp(event.target.value.replace(/\D/g, "").slice(0, 6))
            }
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            autoFocus
            placeholder="000000"
            className="w-full rounded-2xl border border-border bg-surface/50 px-4 py-4 text-center font-mono text-2xl font-bold tracking-[0.5em] outline-none transition placeholder:text-muted-foreground/40 focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10"
          />
        </label>

        <Button className="w-full" loading={loading} disabled={otp.length !== 6}>
          Verify email
        </Button>
      </form>

      <div className="mt-5 flex items-center justify-between gap-3 text-[12px]">
        <button
          type="button"
          onClick={handleResendOtp}
          disabled={resending || cooldown > 0}
          className="inline-flex items-center gap-1.5 font-semibold text-primary disabled:text-muted-foreground"
        >
          <RotateCcw size={13} className={resending ? "animate-spin" : ""} />
          {cooldown > 0 ? `Resend in ${cooldown}s` : "Resend code"}
        </button>
        <button
          type="button"
          onClick={() => navigate("/login")}
          className="font-semibold text-muted-foreground hover:text-foreground"
        >
          Use a different email
        </button>
      </div>
    </AuthCard>
  );
}
