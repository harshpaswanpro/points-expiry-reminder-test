import { play } from './case.js'
import { desert } from './scene.js'
import D from './data.json'
const at = d => ({ day: d, lead: [0, Math.max(0, D.a[d]), Math.max(0, D.b[d])] }), pt = x => (x > 0 ? '+' : '') + x.toFixed(1); let timer = 0
play({
  repo: 'points-expiry-reminder-test', world: desert, look: { exposure: .95, bloom: .22, threshold: 1.25, vignette: .6 }, env: .5, bakeAt: [0, 2, 3], first: { ...at(20), now: true }, replay: 'Run the test',
  views: { intro: t => t ? [[0, 2.5, 11.5], [0, -.6, 0], 56] : [[.6, 1.5, 8.6], [-1.9, 2.0, 0], 46], play: t => t ? [[0, 2.7, 12], [.1, -.8, 0], 58] : [[0, 1.8, 9.6], [.25, 1.05, 0], 46], story: t => t ? [[0, 2.5, 11.6], [0, -.9, 0], 56] : [[-.6, 1.5, 8.8], [2.3, 1.8, 0], 46] },
  game(api) {
    clearInterval(timer); let d = 0
    const show = () => { api.set(at(d)); api.dials([['Day', d, ' of 45', d / 45], ['Message 30 days before', pt(D.a[d]), ' points ahead', Math.max(0, D.a[d]) / 11], ['Message 7 days before', pt(D.b[d]), ' points ahead', Math.max(0, D.b[d]) / 11]]) }
    api.set({ day: 0, lead: [0, 0, 0], now: true }); show(); api.say('One message, but when?', '45,000 members have points that expire on day 45. One group gets a message 30 days before, one gets it 7 days before, and one gets none. The flags show how far each message is ahead of no message. Stop when you are sure.')
    const run = () => { api.say('The test is running', 'A higher flag means more people used their points. Stop when you know the winner.'); api.acts([['Stop, the 30 day message wins', () => stop(1)], ['Stop, the 7 day message wins', () => stop(2)]], false); clearInterval(timer); timer = setInterval(() => { if (api.mode !== 'play') return clearInterval(timer); if (document.getElementById('info').open) return; d++; show(); if (d >= 45) { clearInterval(timer); api.say('The points have expired', 'The test is complete. Which message do you send from now on?'); api.acts([['The 30 day message', () => stop(1)], ['The 7 day message', () => stop(2)]], false) } }, 520) }
    const stop = k => { clearInterval(timer); const early = d < 45, a = D.a[d], b = D.b[d]; api.snd[k === 2 ? 'good' : 'bad'](); const f = d; d = 45; setTimeout(show, early ? 900 : 0); api.say(k === 2 ? early ? 'Right, but you could not know' : 'Right, and you waited' : early ? `You stopped on day ${f}, and chose the wrong one` : 'Look at the flags again', k === 2 ? early ? `On day ${f} the 7 day message was ${pt(b)} ahead and the other one ${pt(a)}. The end proved you right, but the numbers had not.` : 'The 7 day message ends 5.5 points ahead of no message. The 30 day message ends 3.3 ahead.' : early ? `It was ${pt(a)} ahead. Many of those people would have used their points anyway, only later. At the end the 7 day message wins, with 5.5 against 3.3.` : 'The 7 day message ended higher, with 5.5 points against 3.3.'); api.acts([['See the answer', api.story, 'go'], ['Run it again', api.again]]) }
    api.acts([['Start the test', run, 'go']])
  },
  steps: [
    ['+10.9', 'points ahead on day 20', 'The 30 day message looks unbeatable. The other message has not even been sent. It is very tempting to stop here.', at(20)],
    ['Sooner', 'is not the same as more', 'Its lead melts. Many people who acted early would have acted anyway, just before the end. The message moved them forward, and did not win them.', at(36)],
    ['+5.5', 'points for the 7 day message', '35.5% used their points, against 30.0% with no message. The true gain is likely between 4.3 and 6.7. The 30 day message ends at +3.3.', at(45)],
    ['37%', 'of the extra opt-outs came from 14% of members', 'Members with fewer than 500 points cannot buy anything. A message gives them nothing, and many turn messages off. Leave them out.', at(45)],
    ['Day 45', 'was chosen before the test began', 'That is the whole trick: fix the size and the last day first, then do not peek. These members are simulated, so a real programme needs its own test. The rule stays the same.', at(45)]]
})
