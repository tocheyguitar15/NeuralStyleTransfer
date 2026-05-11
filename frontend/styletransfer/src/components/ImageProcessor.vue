<template>
  <div class="flex flex-col items-center space-y-6">
    <ImageUpload 
      label="Upload Content Image" 
      inputId="contentImage" 
      @file-selected="setContentImage" 
    />
    <ImageUpload 
      label="Upload Style Image" 
      inputId="styleImage" 
      @file-selected="setStyleImage" 
    />
    <button 
      class="px-6 py-3 bg-blue-600 text-white rounded-xl shadow-lg hover:bg-blue-700 transition duration-200 transform hover:scale-105"
      @click="submitImages"
      :disabled="isProcessing"
    >
      {{ isProcessing ? "Processing..." : "Submit" }}
    </button>

    <div v-if="isProcessing" class="mt-4 text-gray-500">
      Image is being processed, please wait...
    </div>

    <div v-if="stylizedImageUrl" class="w-full max-w-xl mt-8">
      <h2 class="text-3xl font-semibold text-gray-800 mb-6">Stylized Image (Updated Every 30 Secs):</h2>
      <img :src="stylizedImageUrl" alt="Stylized Result" class="w-full rounded-xl shadow-xl">
    </div>
  </div>
</template>

<script>
import ImageUpload from './ImageUpload.vue';
import axios from "axios";
import '../assets/tailwind.css';

export default {
  components: {
    ImageUpload
  },
  data() {
    return {
      contentImage: null,
      styleImage: null,
      stylizedImageUrl: null,
      isProcessing: false,
      imagePollingInterval: null
    };
  },
  methods: {
    setContentImage(file) {
      this.contentImage = file;
    },
    setStyleImage(file) {
      this.styleImage = file;
    },
    async submitImages() {
      if (!this.contentImage || !this.styleImage) {
        alert("Please upload both images.");
        return;
      }

      const formData = new FormData();
      formData.append("contentImage", this.contentImage);
      formData.append("styleImage", this.styleImage);

      this.isProcessing = true;

      try {
        // Start the style transfer process
        await axios.post("http://localhost:5000/api/style-transfer", formData, {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        });

        // Start polling for the updated image every 30 seconds
        this.startPollingForImage();
      } catch (error) {
        console.error("Error performing style transfer:", error);
        this.isProcessing = false;
      }
    },
    async fetchLatestImage() {
      try {
        const response = await axios.get("http://localhost:5000/api/get-latest-image", {
          responseType: 'blob'
        });
        const imageURL = URL.createObjectURL(response.data);
        // Add timestamp to avoid caching issues
        this.stylizedImageUrl = imageURL;
      } catch (error) {
        console.error("Error fetching latest image:", error);
      }
    },

    async checkProcessingStatus() {
      try {
        const response = await axios.get("http://localhost:5000/api/status");
        this.status = response.data.status;

        // Fetch the latest image if processing or completed
        if (this.status === 'processing' || this.status === 'completed') {
          await this.fetchLatestImage();
        }

        // Stop polling if the processing is completed
        if (this.status === 'completed') {
          this.isProcessing = false;
          clearInterval(this.imagePollingInterval);
        }
      } catch (error) {
        console.error("Error checking status:", error);
      }
    },
    startPollingForImage() {
      // Poll every 30 seconds
      this.imagePollingInterval = setInterval(async () => {
        await this.checkProcessingStatus();  // Poll status and fetch image
      }, 30000);
    }
  },
  beforeDestroy() {
    // Clear polling interval if the component is destroyed
    if (this.imagePollingInterval) {
      clearInterval(this.imagePollingInterval);
    }
  }
};
</script>

<style>
/* No custom styles needed */
</style>
