// TanStack Query hooks wrapping the API client.
import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import { api } from "./client";
import type {
  AnalysisStartResponse,
  Creative,
  CreativeCreate,
  CreativeFile,
  ExtractedContent,
  FileUploadResponse,
  Project,
  ReportDetail,
  ReviewDecision,
  ReviewDecisionCreate,
} from "../types";

export const queryKeys = {
  creatives: ["creatives"] as const,
  creative: (id: string) => ["creatives", id] as const,
  files: (id: string) => ["creatives", id, "files"] as const,
  report: (id: string) => ["creatives", id, "report"] as const,
  extracted: (id: string) => ["creatives", id, "extracted-content"] as const,
  projects: ["projects"] as const,
};

// ---- Projects ----
export function useProjects() {
  return useQuery({
    queryKey: queryKeys.projects,
    queryFn: () => api.get<Project[]>("/projects"),
  });
}

// ---- Creatives ----
export function useCreatives() {
  return useQuery({
    queryKey: queryKeys.creatives,
    queryFn: () => api.get<Creative[]>("/creatives"),
  });
}

export function useCreative(id: string) {
  return useQuery({
    queryKey: queryKeys.creative(id),
    queryFn: () => api.get<Creative>(`/creatives/${id}`),
    enabled: Boolean(id),
  });
}

export function useCreateCreative() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: CreativeCreate) =>
      api.post<Creative>("/creatives", payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.creatives }),
  });
}

// ---- Files ----
export function useCreativeFiles(id: string) {
  return useQuery({
    queryKey: queryKeys.files(id),
    queryFn: () => api.get<CreativeFile[]>(`/creatives/${id}/files`),
    enabled: Boolean(id),
  });
}

export function useUploadFile(creativeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => {
      const form = new FormData();
      form.append("file", file);
      return api.postForm<FileUploadResponse>(
        `/creatives/${creativeId}/files`,
        form,
      );
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.files(creativeId) });
      qc.invalidateQueries({ queryKey: queryKeys.creative(creativeId) });
    },
  });
}

// ---- Analysis ----
export function useRunAnalysis(creativeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () =>
      api.post<AnalysisStartResponse>(`/creatives/${creativeId}/analyze`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.creative(creativeId) });
      qc.invalidateQueries({ queryKey: queryKeys.report(creativeId) });
      qc.invalidateQueries({ queryKey: queryKeys.creatives });
    },
  });
}

// ---- Results ----
export function useReport(creativeId: string) {
  return useQuery({
    queryKey: queryKeys.report(creativeId),
    queryFn: () => api.get<ReportDetail>(`/creatives/${creativeId}/report`),
    enabled: Boolean(creativeId),
    retry: false,
  });
}

export function useExtractedContent(creativeId: string) {
  return useQuery({
    queryKey: queryKeys.extracted(creativeId),
    queryFn: () =>
      api.get<ExtractedContent>(`/creatives/${creativeId}/extracted-content`),
    enabled: Boolean(creativeId),
    retry: false,
  });
}

// ---- Review ----
export function useCreateReviewDecision(creativeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ReviewDecisionCreate) =>
      api.post<ReviewDecision>(
        `/creatives/${creativeId}/review-decisions`,
        payload,
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.creative(creativeId) });
      qc.invalidateQueries({ queryKey: queryKeys.creatives });
    },
  });
}
