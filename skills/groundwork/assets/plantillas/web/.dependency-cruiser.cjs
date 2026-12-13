/**
 * Regla de dependencia de la arquitectura limpia (ADR-0001).
 * Las dependencias apuntan hacia adentro: web → infrastructure → application → domain.
 */
module.exports = {
  forbidden: [
    {
      name: 'domain-es-puro',
      comment: 'El dominio no depende de ninguna otra capa ni de librerías de E/S.',
      severity: 'error',
      from: { path: '^packages/domain/src' },
      to: {
        path: [
          '(^packages/|@{{SCOPE}}/)(application|infrastructure)',
          '^apps/',
          '(node_modules/|^)(@supabase|next|react|kysely|postgres)',
        ],
      },
    },
    {
      name: 'domain-sin-node',
      comment: 'El dominio también corre en el navegador: sin fs, path, etc.',
      severity: 'error',
      from: { path: '^packages/domain/src' },
      to: { dependencyTypes: ['core'] },
    },
    {
      name: 'application-solo-depende-del-dominio',
      severity: 'error',
      from: { path: '^packages/application/src' },
      to: {
        path: [
          '(^packages/|@{{SCOPE}}/)infrastructure',
          '^apps/',
          'node_modules/(@supabase|next|react|kysely|postgres)',
        ],
      },
    },
    {
      name: 'infraestructura-no-conoce-la-web',
      severity: 'error',
      from: { path: '^packages/infrastructure/src' },
      to: { path: '^apps/' },
    },
    {
      name: 'componentes-sin-infraestructura',
      comment: 'Solo server/ conoce las implementaciones concretas (contenedor de composición).',
      severity: 'error',
      from: { path: '^apps/web/src/(features|shared|app)' },
      to: { path: '((^packages/|@{{SCOPE}}/)infrastructure|node_modules/(kysely|postgres))' },
    },
    { name: 'sin-ciclos', severity: 'error', from: {}, to: { circular: true } },
  ],
  options: {
    doNotFollow: { path: 'node_modules' },
    tsPreCompilationDeps: true,
    combinedDependencies: true,
    exclude: { path: String.raw`(\.test\.tsx?$|/(test|e2e|node_modules|dist|build|\.next|\.turbo)/)` },
  },
};
