import axiosClient from "./axiosClient";

// ==========================================
// ASK ANALYTICS QUESTION
// ==========================================

export const askAnalyticsQuestion = async ({
  datasetId,
  question,
  useAI = true,
}) => {
  const { data } = await axiosClient.post(
    "/analytics/ask",
    {
      dataset_id: Number(datasetId),
      question: question.trim(),
      use_ai: useAI,
    }
  );

  return data;
};