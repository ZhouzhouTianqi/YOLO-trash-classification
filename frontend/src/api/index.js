import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
  timeout: 10000,
});

// 上传图片进行检测
export function uploadImage(imageFile) {
  const formData = new FormData();
  formData.append("image", imageFile);

  return api.post("/predict", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
}

export default api;
