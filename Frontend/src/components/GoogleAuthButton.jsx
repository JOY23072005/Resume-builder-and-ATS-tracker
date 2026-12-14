import { GoogleLogin } from "@react-oauth/google";
import toast from "react-hot-toast";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import { useRef } from "react";

export default function GoogleAuthButton() {
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const hiddenButtonRef = useRef();

  const handleSuccess = async (credentialResponse) => {
    try {
      const res = await api.post("/auth/google", {
        credential: credentialResponse.credential,
      });

      setUser(res.data.user);
      toast.success("Logged in successfully");
      navigate("/dashboard");
    } catch (error) {
      toast.error(
        error.response?.data?.message || "Google login failed. Try again."
      );
    }
  };

  return (
    <>
      <div className="relative my-6">
        <div className="absolute inset-0 flex items-center">
          <div className="w-full border-t border-border" />
        </div>
        <div className="relative flex justify-center">
          <span className="bg-background px-3 text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
            or continue with
          </span>
        </div>
      </div>

      <div ref={hiddenButtonRef} className="hidden">
        <GoogleLogin
          onSuccess={handleSuccess}
          onError={() => toast.error("Google authentication failed")}
        />
      </div>

      <button
        type="button"
        onClick={() => {
          hiddenButtonRef.current
            ?.querySelector('div[role="button"]')
            ?.click();
        }}
        className="flex w-full items-center justify-center gap-3 rounded-full border border-border bg-card px-4 py-3.5 text-sm font-bold transition hover:border-primary/40 hover:bg-surface"
      >
        <img src="/google.svg" className="h-4 w-4" alt="" />
        Continue with Google
      </button>
    </>
  );
}
