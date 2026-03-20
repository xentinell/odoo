# -*- coding: utf-8 -*-
{
    'name': 'Custodia Logística',
    'version': '19.0.2.1',
    'summary': 'Gestión de servicios y alertas de custodia con portal y calendario',
    'category': 'Operations',
    'author': 'Xentinell',
    'license': 'OEEL-1',
    'depends': [
        'base',
        'mail',
        'website',
        'portal',
    ],
    'data': [
        'views/custodia_service_views.xml',
        'views/custodia_service_list_view.xml',
        'views/portal_templates.xml',
        'views/portal_service_form.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
            'custodia_logistica/static/src/js/route_map.js',
        ],
    },
    'installable': True,
    'application': True,
}
