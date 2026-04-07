import type { ApiResponse } from "../types";

async function handleResponse(res: Response): Promise<ApiResponse> {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`HTTP ${res.status}: ${text}`);
  }
  return res.json();
}

export function useApi() {
  async function uploadFiles(
    ecoles: File,
    professionnels: File,
    maxSchoolsPerVol: number,
  ): Promise<ApiResponse> {
    const form = new FormData();
    form.append("ecoles", ecoles);
    form.append("professionnels", professionnels);
    const res = await fetch(
      `/api/upload?max_schools_per_vol=${maxSchoolsPerVol}`,
      { method: "POST", body: form },
    );
    return handleResponse(res);
  }

  async function recalculate(
    maxSchoolsPerVol: number,
  ): Promise<ApiResponse> {
    const res = await fetch(
      `/api/recalculate?max_schools_per_vol=${maxSchoolsPerVol}`,
    );
    return handleResponse(res);
  }

  async function loadDemo(
    maxSchoolsPerVol: number,
  ): Promise<ApiResponse> {
    const res = await fetch(
      `/api/demo?max_schools_per_vol=${maxSchoolsPerVol}`,
    );
    return handleResponse(res);
  }

  return { uploadFiles, recalculate, loadDemo };
}
