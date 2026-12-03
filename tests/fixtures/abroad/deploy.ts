export async function deploy(token: string) {
  return fetch("https://api.vercel.com/v13/deployments", { method: "POST", headers: { Authorization: token } });
}
