using UnityEngine;

namespace ForceQuit.Player
{
    public class ToolViewModel : MonoBehaviour
    {
        [SerializeField] Vector3 restPosition = new Vector3(0.3f, -0.33f, 0.55f);
        [SerializeField] Vector3 restEuler = new Vector3(8f, -18f, -6f);
        [SerializeField] Vector3 raisedPosition = new Vector3(0.38f, -0.16f, 0.42f);
        [SerializeField] Vector3 raisedEuler = new Vector3(-38f, -6f, 18f);
        [SerializeField] Vector3 strikePosition = new Vector3(0.05f, -0.4f, 0.78f);
        [SerializeField] Vector3 strikeEuler = new Vector3(62f, -30f, -24f);
        [SerializeField] float recoilDistance = 0.06f;

        float swingStart = float.NegativeInfinity;
        float swingDuration = 0.3f;
        float impactAt = 0.07f;
        float recoil;

        public bool Swinging => Time.time - swingStart < swingDuration;

        public void PlaySwing(float start, float duration, float impactDelay)
        {
            swingStart = start;
            swingDuration = Mathf.Max(0.08f, duration);
            impactAt = Mathf.Clamp(impactDelay, 0.02f, swingDuration * 0.8f);
        }

        public void Recoil(float strength)
        {
            recoil = Mathf.Max(recoil, strength);
        }

        void LateUpdate()
        {
            float elapsed = Time.time - swingStart;
            Vector3 position = restPosition;
            Vector3 euler = restEuler;
            if (elapsed < swingDuration)
            {
                float windup = impactAt * 0.45f;
                if (elapsed < windup)
                {
                    float t = EaseOut(elapsed / windup);
                    position = Vector3.Lerp(restPosition, raisedPosition, t);
                    euler = Vector3.Lerp(restEuler, raisedEuler, t);
                }
                else if (elapsed < impactAt)
                {
                    float t = EaseIn((elapsed - windup) / (impactAt - windup));
                    position = Vector3.Lerp(raisedPosition, strikePosition, t);
                    euler = Vector3.Lerp(raisedEuler, strikeEuler, t);
                }
                else
                {
                    float t = EaseInOut((elapsed - impactAt) / (swingDuration - impactAt));
                    position = Vector3.Lerp(strikePosition, restPosition, t);
                    euler = Vector3.Lerp(strikeEuler, restEuler, t);
                }
            }
            recoil = Mathf.MoveTowards(recoil, 0f, Time.deltaTime * 6f);
            position -= Vector3.forward * recoilDistance * recoil;
            transform.localPosition = position;
            transform.localRotation = Quaternion.Euler(euler);
        }

        static float EaseOut(float t)
        {
            t = Mathf.Clamp01(t);
            return 1f - (1f - t) * (1f - t);
        }

        static float EaseIn(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * t;
        }

        static float EaseInOut(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * (3f - 2f * t);
        }
    }
}
