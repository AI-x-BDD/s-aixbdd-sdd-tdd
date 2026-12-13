<script setup>
const props = defineProps({
  messages: { type: Array, required: true },
  disabled: Boolean,
  error: String,
  sendMessage: { type: Function, required: true },
})
const draft = defineModel({ type: String, required: true })

function plainText(body) {
  if (!body.includes('<')) return body

  // 在未掛載的範本中解析標籤，保留玩家直接輸入的實體字串。
  const template = document.createElement('template')
  template.innerHTML = body.replaceAll('&', '&amp;')
  return templateText(template.content)
}

function templateText(fragment) {
  // 巢狀 template 的文字在獨立片段中，外層 textContent 會略過它。
  for (const nested of fragment.querySelectorAll('template')) {
    if (nested.content) nested.replaceWith(templateText(nested.content))
  }
  return fragment.textContent
}

async function submit() {
  const body = draft.value
  if (await props.sendMessage(body) && draft.value === body) draft.value = ''
}
</script>

<template>
  <section class="online-chat" aria-label="聊天室">
    <h2>聊天室</h2>
    <ol aria-label="房內訊息">
      <li v-for="message in messages" :key="message.messageNumber">
        <strong>{{ message.nickname }}</strong>
        <span>{{ plainText(message.body) }}</span>
      </li>
    </ol>
    <form @submit.prevent="submit">
      <label for="online-message">訊息</label>
      <textarea id="online-message" v-model="draft" rows="2" :aria-invalid="!!error"
        :aria-describedby="error ? 'online-message-error' : undefined"></textarea>
      <p v-if="error" id="online-message-error" role="alert">{{ error }}</p>
      <button type="submit" :disabled="disabled">傳送</button>
    </form>
  </section>
</template>

<style scoped>
.online-chat { border-top: 1px solid #d7d0c0; margin-block: 1rem; padding-block: .75rem; }
.online-chat h2 { margin: 0 0 .5rem; }
.online-chat ol {
  list-style: none;
  max-block-size: 12rem;
  overflow-y: auto;
  margin: 0 0 .75rem;
  padding: 0;
}
.online-chat li { padding-block: .4rem; overflow-wrap: anywhere; }
.online-chat li strong { display: block; }
.online-chat li span { white-space: pre-wrap; }
.online-chat form { display: grid; justify-items: start; gap: .4rem; }
.online-chat textarea {
  box-sizing: border-box;
  width: 100%;
  padding: .5rem;
  border: 1px solid #d7d0c0;
  border-radius: .35rem;
  background: #faf8f2;
  color: #282d24;
  font: inherit;
  resize: vertical;
}
.online-chat [role="alert"] { margin: 0; color: #88402d; }
</style>
