import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { login, sendVerificationOtp } from "../services/auth.service.js";
import { useAuth } from "../context/AuthContext.jsx";
import toast from "react-hot-toast";
import AuthCard from "../components/cards/AuthCard.jsx";
import Form from "../components/Form.jsx";
import GoogleAuthButton from "../components/GoogleAuthButton";

export default function Login() {
  const navigate = useNavigate();
  const { setUser } = useAuth();

  const [form, setForm] = useState({ email: "", password: "" });
  const [loading, setLoading] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);

    try {
      const res = await login(form);
      if (res?.data?.token) {
        localStorage.setItem("token", res.data.token);
      }
      setUser(res.data.user);
      navigate("/dashboard");
    } catch (error) {
      if (error.response?.status === 403) {
        try {
          await sendVerificationOtp({ email: form.email });
        } catch {
          toast.error("We couldn't resend the code. Try again from the next screen.");
        }
        navigate("/verify-email", { state: { email: form.email } });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthCard
      eyebrow="Welcome back"
      title="Pick up where you left off."
      subtitle="Sign in to your resumes, scores and live job matches."
    >
      <Form
        fields={[
          {
            name: "email",
            label: "Email address",
            placeholder: "you@example.com",
            type: "email",
            autoComplete: "email",
          },
          {
            name: "password",
            label: "Password",
            placeholder: "Your password",
            type: "password",
            autoComplete: "current-password",
          },
        ]}
        values={form}
        setValues={setForm}
        buttonText="Sign in"
        onSubmit={submit}
        loading={loading}
      />

      <div className="mt-4 flex items-center justify-between text-[12px]">
        <Link
          to="/forgot-password"
          className="font-semibold text-primary hover:underline"
        >
          Forgot password?
        </Link>
        <Link
          to="/signup"
          className="font-semibold text-muted-foreground hover:text-foreground"
        >
          Create an account
        </Link>
      </div>

      <GoogleAuthButton />
    </AuthCard>
  );
}
