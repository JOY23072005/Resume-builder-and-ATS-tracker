import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { signup, sendVerificationOtp } from "../services/auth.service.js";
import AuthCard from "../components/cards/AuthCard.jsx";
import Form from "../components/Form.jsx";
import GoogleAuthButton from "../components/GoogleAuthButton.jsx";

export default function Signup() {
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);

    try {
      const email = form.email;
      await signup(form);

      try {
        await sendVerificationOtp({ email });
      } catch {
        toast.error("Account created, but the code didn't send. Resend it below.");
      }

      navigate("/verify-email", { state: { email } });
    } catch {
      // The service surfaces the error toast.
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthCard
      eyebrow="Start free"
      title="Build a resume that gets read."
      subtitle="One calm workspace for AI writing, ATS scoring and live job matches. No credit card."
    >
      <Form
        fields={[
          {
            name: "name",
            label: "Full name",
            placeholder: "Alex Morgan",
            autoComplete: "name",
          },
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
            placeholder: "At least 8 characters",
            type: "password",
            autoComplete: "new-password",
          },
        ]}
        values={form}
        setValues={setForm}
        buttonText="Create my account"
        onSubmit={submit}
        loading={loading}
      />

      <GoogleAuthButton />

      <div className="mt-6 text-center text-[12px] text-muted-foreground">
        Already have an account?{" "}
        <Link to="/login" className="font-bold text-primary hover:underline">
          Sign in
        </Link>
      </div>
    </AuthCard>
  );
}
