// ==========================================================
// EntryAbility.ts  ·  记账App入口
// ==========================================================
import UIAbility from '@ohos.app.ability.UIAbility';
import window from '@ohos.window';

export default class EntryAbility extends UIAbility {
  onWindowStageCreate(windowStage: window.WindowStage) {
    windowStage.loadContent('pages2/HomePage', (err) => {
      if (err) console.error('Failed to load HomePage', err);
    });
  }
}