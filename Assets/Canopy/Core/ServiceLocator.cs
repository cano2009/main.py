// Canopy — tiny service locator. Systems register their implementation of an
// interface here and resolve dependencies through interfaces (loose coupling).
// Deliberately minimal; can be swapped for proper DI later without touching callers.
using System;
using System.Collections.Generic;

namespace Canopy.Core
{
    public interface IGameService
    {
        // Called once after all services are registered. Return a task so a
        // service can do async setup (connect, load prefs) without blocking.
        System.Threading.Tasks.Task InitializeAsync();
        void Shutdown();
    }

    public static class ServiceLocator
    {
        static readonly Dictionary<Type, object> _services = new Dictionary<Type, object>();

        public static void Register<T>(T service) where T : class
        {
            _services[typeof(T)] = service ?? throw new ArgumentNullException(nameof(service));
        }

        public static T Get<T>() where T : class
        {
            return _services.TryGetValue(typeof(T), out var s) ? (T)s : null;
        }

        public static bool TryGet<T>(out T service) where T : class
        {
            service = Get<T>();
            return service != null;
        }

        public static void Clear() => _services.Clear();
    }
}
