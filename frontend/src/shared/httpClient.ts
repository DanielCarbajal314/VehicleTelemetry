import axios from "axios";

const client = axios.create({
  baseURL: "http://localhost:8000",
});

export async function get<T>(url: string): Promise<T> {
  const { data } = await client.get<T>(url);
  return data;
}

export async function post<T, B = unknown>(url: string, body: B): Promise<T> {
  const { data } = await client.post<T>(url, body);
  return data;
}
