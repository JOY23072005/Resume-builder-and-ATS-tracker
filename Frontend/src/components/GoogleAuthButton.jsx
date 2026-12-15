import { GoogleLogin } from "@react-oauth/google";
import toast from "react-hot-toast";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

const GOOGLE_BUTTON_WIDTH = 400;

export default function GoogleAuthButton() {
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID;

  const handleSuccess = async (credentialResponse) => {
    try {
      const res = await api.post("/auth/google", {
        credential: credentialResponse.credential,
      });

      setUser(res.data.user);
      toast.success("Logged in successfully");
      navigate("/dashboard");
    } catch (error) {
      const data = error.response?.data;
      toast.error(
        data?.detail || data?.message || "Google login failed. Try again."
      );
    }
  };

  const handleError = () => {
    toast.error(
      `Google sign-in was blocked. Add ${window.location.origin} under "Authorized JavaScript origins" for this OAuth client in Google Cloud.`,
      { duration: 8000 }
    );
  };

  const divider = (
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
  );

  if (!clientId) {
    return (
      <>
        {divider}
        <button
          type="button"
          onClick={() =>
            toast.error(
              "Google sign-in is not configured. Set VITE_GOOGLE_CLIENT_ID and restart the app."
            )
          }
          className="flex w-full items-center justify-center gap-3 rounded-full border border-border bg-card px-4 py-3.5 text-sm font-bold opacity-70"
        >
          <img src="/google.svg" className="h-4 w-4" alt="" />
          Continue with Google
        </button>
      </>
    );
  }

  return (
    <>
      {divider}

      {/*
        The Google Identity Services button must stay in the layout (it will
        not render inside display:none). We keep it invisible but clickable on
        top of our own button so the popup still opens from a real user gesture.
      */}
      <div className="relative">
        <div
          aria-hidden="true"
          className="pointer-events-none flex w-full items-center justify-center gap-3 rounded-full border border-border bg-card px-4 py-3.5 text-sm font-bold"
        >
          <img src="/google.svg" className="h-4 w-4" alt="" />
          Continue with Google
        </div>

        <div className="absolute inset-0 z-10 flex items-center justify-center overflow-hidden rounded-full opacity-0">
          <div className="scale-[1.12]">
            <GoogleLogin
              onSuccess={handleSuccess}
              onError={handleError}
              theme="outline"
              shape="pill"
              size="large"
              text="continue_with"
              logo_alignment="center"
              width={GOOGLE_BUTTON_WIDTH}
            />
          </div>
        </div>
      </div>
    </>
  );
}
