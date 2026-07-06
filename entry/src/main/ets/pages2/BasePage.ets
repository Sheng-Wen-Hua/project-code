// ==========================================================
// 通用页眉（封装成 BasePage，所有子页直接引用）
// ==========================================================
import router from '@ohos.router';
@Entry
@Component
export struct BasePage {
  @Builder
  build() {
    Row() {
      ForEach(['首页', '收入', '支出', '历史记录'], (item: string) => {
        Text(item)
          .fontSize(16)
          .fontColor(router.getState()?.path.includes('IncomePage') ? '#007AFF' : '#666')
          .onClick(() => {
            const map: Record<string, string> = {
              '首页': 'pages2/HomePage',
              '收入': 'pages2/IncomePage1',
              '支出': 'pages2/ExpensePage',
              '历史记录': 'pages2/HistoryPage'
            };
            router.replaceUrl({ url: map[item] });
          })
          .layoutWeight(1)
          .textAlign(TextAlign.Center)
      })
    }
    .width('100%')
    .padding({ top: 12, bottom: 12 })
    .backgroundColor(Color.White)
  }
}