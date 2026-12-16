import api from "./api";
import toast from "react-hot-toast";

const fail = (error, fallback) => {
  toast.error(error.response?.data?.message || fallback);
  throw error;
};

export const reviewResume = async (resumeId, text, resume = null) => {
  try {
    const res = await api.post("/ai/review", {
      resume_id: resumeId,
      text,
      ...(resume ? { resume } : {}),
    });
    return res.data;
  } catch (error) {
    return fail(error, "Could not score and suggest fixes");
  }
};
