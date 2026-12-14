import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import AuthCard from "../components/cards/AuthCard";
import Input from "../components/Input";
import Button from "../components/Button";
import {
  forgotPassword,
  verifyResetOtp,
  resetPassword,
} from "../services/auth.service";

export default function ForgotPassword() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSendOtp = async (event) => {
    event.preventDefault();
    setLoading(true);
    try {
      await forgotPassword({ email });
      setStep(2);
    } catch {
      // The service surfaces the error toast.
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (event) => {
    event.preventDefault();
    setLoading(true);
    try {
      await verifyResetOtp({ email, otp });
      await resetPassword({ email, otp, newPassword });
      toast.success("Password updated. Sign in with your new password.");
      navigate("/login");
    } catch {
      // The service surfaces the error toast.
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthCard
      eyebrow={step === 1 ? "Password reset" : "Choose a new password"}
      title={step === 1 ? "Forgot your password?" : "Almost back in."}
      subtitle={
        step === 1
          ? "Enter the email on your account and we'll send a one-time code."
          : `Enter the code sent to ${email} and choose a new password.`
      }
    >
      <div className="mb-6 flex items-center gap-2">
        {[1, 2].map((item) => (
          <span
            key={item}
            className={`h-1.5 flex-1 rounded-full transition ${
              step >= item ? "bg-primary" : "bg-border"
            }`}
          />
        ))}
      </div>

      {step === 1 ? (
        <form onSubmit={handleSendOtp} className="space-y-4">
          <Input
            label="Email address"
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            value={email}
            required
            onChange={(event) => setEmail(event.target.value)}
          />
          <Button className="w-full" loading={loading}>
            Send reset code
          </Button>
        </form>
      ) : (
        <form onSubmit={handleResetPassword} className="space-y-4">
          <Input
            label="Reset code"
            value={otp}
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            placeholder="000000"
            required
            onChange={(event) =>
              setOtp(event.target.value.replace(/\D/g, "").slice(0, 6))
            }
            className="text-center font-mono text-xl tracking-[0.4em]"
          />

          <div className="flex items-center justify-between text-[11px]">
            <button
              type="button"
              onClick={() => forgotPassword({ email })}
              className="font-semibold text-primary hover:underline"
            >
              Resend code
            </button>
            <button
              type="button"
              onClick={() => setStep(1)}
              className="font-semibold text-muted-foreground hover:text-foreground"
            >
              Change email
            </button>
          </div>

          <Input
            label="New password"
            value={newPassword}
            type="password"
            autoComplete="new-password"
            placeholder="At least 8 characters"
            required
            onChange={(event) => setNewPassword(event.target.value)}
          />

          <Button className="w-full" loading={loading}>
            Update password
          </Button>
        </form>
      )}

      <p className="mt-6 text-center text-[12px] text-muted-foreground">
        Remembered it?{" "}
        <Link to="/login" className="font-bold text-primary hover:underline">
          Back to sign in
        </Link>
      </p>
    </AuthCard>
  );
}
