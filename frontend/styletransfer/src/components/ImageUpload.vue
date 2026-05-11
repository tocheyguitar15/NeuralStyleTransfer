<template>
    <div class="flex flex-col items-center">
      <label :for="inputId" class="text-lg font-semibold text-gray-700 mb-2">{{ label }}</label>
      <input 
        type="file" 
        :id="inputId" 
        class="block w-full text-sm text-gray-900 border border-gray-300 rounded-lg cursor-pointer focus:outline-none bg-gray-50 p-2 hover:bg-gray-100 transition duration-200"
        @change="handleFileChange"
      />
    </div>
  </template>
  
  <script>
  import '../assets/tailwind.css';
  export default {
    props: {
      label: {
        type: String,
        required: true
      },
      inputId: {
        type: String,
        required: true
      }
    },
    methods: {
      handleFileChange(event) {
        const file = event.target.files[0];
        this.$emit('file-selected', file);
      }
    }
  };
  </script>
  
  <style >
  /* No custom styles needed */
  </style>
  