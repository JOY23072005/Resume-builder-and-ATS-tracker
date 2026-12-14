import api from "./api";
import toast from "react-hot-toast";

const errorMessage = (error) =>
  error.response?.data?.message || "Unable to load job matches";

export const getJobMatches = async ({ resumeId, query, limit = 12 } = {}) => {
  const params = { limit };
  if (resumeId) params.resume_id = resumeId;
  if (query?.trim()) params.query = query.trim();

  try {
    const res = await api.get("/jobs/matches", { params });
    return res.data;
  } catch (error) {
    toast.error(errorMessage(error));
    throw error;
  }
};
