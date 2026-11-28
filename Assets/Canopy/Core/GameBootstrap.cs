// Canopy — single entry point. Put one GameBootstrap in the boot scene. It owns
// the ServiceLocator lifecycle and initializes registered services in order.
// No gameplay here; systems register themselves (added in later stages) and this
// just wires them up. Engine-dependent (MonoBehaviour), so it lives in Canopy.Core.
using System.Collections.Generic;
using UnityEngine;

namespace Canopy.Core
{
    [DefaultExecutionOrder(-1000)]
    public class GameBootstrap : MonoBehaviour
    {
        public static GameBootstrap Instance { get; private set; }

        // Services register here before InitializeAsync runs (e.g. from Awake of
        // their own components, or a composition root added in a later stage).
        readonly List<IGameService> _ordered = new List<IGameService>();

        void Awake()
        {
            if (Instance != null) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }

        public void Add(IGameService service)
        {
            if (service == null) return;
            _ordered.Add(service);
        }

        async void Start()
        {
            // Initialize in registration order; a failure is logged, not swallowed.
            foreach (var s in _ordered)
            {
                try { await s.InitializeAsync(); }
                catch (System.Exception e)
                {
                    Debug.LogError($"[Canopy] Service {s.GetType().Name} failed to init: {e}");
                }
            }
            Debug.Log($"[Canopy] Bootstrap complete — {_ordered.Count} service(s) initialized.");
        }

        void OnDestroy()
        {
            if (Instance != this) return;
            for (int i = _ordered.Count - 1; i >= 0; i--) _ordered[i].Shutdown();
            ServiceLocator.Clear();
            Instance = null;
        }
    }
}
