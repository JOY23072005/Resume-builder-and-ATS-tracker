import api from "./api";
import toast from "react-hot-toast";

const fail = (error, fallback) => {
  toast.error(error.response?.data?.message || fallback);
  throw error;
};

export const scoreResume = async (resumeId, text) => {
  try {
    const res = await api.post("/ai/ats-score", {
      resume_id: resumeId,
      text,
    });
    return res.data;
  } catch (error) {
    return fail(error, "Could not score the resume");
  }
};

export const suggestSection = async (resumeId, section, jobDescription = "") => {
  try {
    const res = await api.post("/ai/suggest", {
      resume_id: resumeId,
      section,
      job_description: jobDescription || null,
    });
    return res.data;
  } catch (error) {
    return fail(error, "Could not generate suggestions");
  }
};

export const generateSummary = async (resumeId, jobDescription = "") => {
  try {
    const res = await api.post("/ai/summary", {
      resume_id: resumeId,
      job_description: jobDescription || null,
    });
    return res.data;
  } catch (error) {
    return fail(error, "Could not generate a summary");
  }
};
