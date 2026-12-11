export async function api(path, options = {}) {
  let response;
  try {
    response = await fetch(`/api${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        "X-Requested-With": "HealthNote",
        ...options.headers,
      },
    });
  } catch {
    throw new Error(
      "Cannot reach the server. Check that the FastAPI backend is running.",
    );
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(
      data.error ||
        data.detail ||
        "The request failed. Check the backend and MySQL connection.",
    );
    error.fields = data.fields || {};
    error.status = response.status;
    throw error;
  }
  return data;
}

export function patientPayload(patient) {
  return Object.fromEntries(
    [
      "full_name",
      "date_of_birth",
      "email",
      "glucose",
      "haemoglobin",
      "cholesterol",
    ].map((key) => [key, patient[key]]),
  );
}
