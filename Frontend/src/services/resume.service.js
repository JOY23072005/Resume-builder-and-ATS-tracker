import api from "./api";
import toast from "react-hot-toast";

const handleError = (error) => {
  const message =
    error.response?.data?.message ||
    "Something went wrong";

  toast.error(message);
  throw error;
};

export const createResume = async (data = {}) => {
  try {
    const res = await api.post("/resume", data);

    toast.success("Resume created successfully");

    return res;
  } catch (error) {
    handleError(error);
  }
};

export const getAllResumes = async () => {
  try {
    const res = await api.get("/resume");

    return res;
  } catch (error) {
    handleError(error);
  }
};

export const getResumeById = async (id) => {
  try {
    const res = await api.get(`/resume/${id}`);

    return res;
  } catch (error) {
    handleError(error);
  }
};

export const updateResume = async (id, data) => {
  try {
    const res = await api.put(`/resume/${id}`, data);

    // toast.success("Resume updated successfully");

    return res;
  } catch (error) {
    handleError(error);
  }
};

export const deleteResume = async (id) => {
  try {
    const res = await api.delete(`/resume/${id}`);

    toast.success("Resume deleted successfully");

    return res;
  } catch (error) {
    handleError(error);
  }
};

// The backend renders the preview with the same Jinja templates as the PDF
// export, so the preview cannot drift from the downloaded file. Sending a
// `resume` previews a live editor draft; omitting it previews the fixed sample.
export const renderResumePreview = async ({ template, density, accent, resume } = {}) => {
  const res = await api.post(
    "/resume/preview",
    { template, density, accent, resume },
    { responseType: "text" }
  );

  return typeof res.data === "string" ? res.data : String(res.data);
};

export const exportToPdf = async (id, filename = "resume.pdf") => {
  try {
    const res = await api.post(`/resume/${id}/export`, null, {
      responseType: "blob",
    });

    const blob = new Blob([res.data], {
      type: "application/pdf",
    });

    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => window.URL.revokeObjectURL(url), 1000);

    toast.success("Resume downloaded");

    return res;
  } catch (error) {
    // Error bodies arrive as blobs because responseType is "blob".
    let message = "Something went wrong";

    if (error.response?.data instanceof Blob) {
      try {
        const parsed = JSON.parse(await error.response.data.text());
        message = parsed.message || message;
      } catch {
        // Keep the default message for non-JSON bodies.
      }
    } else {
      message = error.response?.data?.message || message;
    }

    toast.error(message);

    throw error;
  }
};