import pool from '@/lib/db';

// Серверный компонент — данные тянем напрямую из БД
export default async function CompaniesPage({ searchParams }) {
  const params = await searchParams;
  const search = params?.search || '';
  const city = params?.city || '';

  // Строим запрос с фильтрами
  let query = `
    SELECT id, name, category, city, address, rating, reviews_count, site, phone
    FROM companies
    WHERE 1=1
  `;
  const queryParams = [];

  if (search) {
    queryParams.push(`%${search}%`);
    query += ` AND name ILIKE $${queryParams.length}`;
  }

  if (city) {
    queryParams.push(city);
    query += ` AND city = $${queryParams.length}`;
  }

  query += ' ORDER BY name LIMIT 100';

  const { rows: companies } = await pool.query(query, queryParams);

  // Получаем список городов для фильтра
  const { rows: cities } = await pool.query(
    'SELECT DISTINCT city FROM companies ORDER BY city'
  );

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-6 text-gray-900">Компании</h1>

        {/* Форма поиска и фильтра */}
        <form className="mb-6 flex gap-4">
          <input
            type="text"
            name="search"
            defaultValue={search}
            placeholder="Поиск по названию..."
            className="border border-gray-300 rounded px-4 py-2 flex-1 text-gray-900 bg-white"
          />
          <select
            name="city"
            defaultValue={city}
            className="border border-gray-300 rounded px-4 py-2 text-gray-900 bg-white"
          >
            <option value="">Все города</option>
            {cities.map((c) => (
              <option key={c.city} value={c.city}>
                {c.city}
              </option>
            ))}
          </select>
          <button
            type="submit"
            className="bg-blue-500 text-white px-6 py-2 rounded hover:bg-blue-600 font-medium"
          >
            Найти
          </button>
        </form>

        {/* Таблица компаний */}
        <div className="overflow-x-auto bg-white rounded-lg shadow">
          <table className="min-w-full">
            <thead className="bg-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Название</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Категория</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Город</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Рейтинг</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Отзывы</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Сайт</th>
                <th className="px-4 py-3 text-left text-gray-900 font-semibold border-b">Телефон</th>
              </tr>
            </thead>
            <tbody>
              {companies.map((company) => {
                const ratingNum = parseFloat(company.rating);
                
                return (
                  <tr key={company.id} className="hover:bg-gray-50">
                    <td className="px-4 py-2 border-b text-gray-900">{company.name}</td>
                    <td className="px-4 py-2 border-b text-gray-700">{company.category}</td>
                    <td className="px-4 py-2 border-b text-gray-700">{company.city}</td>
                    <td className="px-4 py-2 border-b text-gray-900">
                      {!isNaN(ratingNum) ? ratingNum.toFixed(1) : '—'}
                    </td>
                    <td className="px-4 py-2 border-b text-gray-900">{company.reviews_count}</td>
                    <td className="px-4 py-2 border-b">
                      {company.site ? (
                        <a
                          href={company.site}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:underline font-medium"
                        >
                          Сайт
                        </a>
                      ) : (
                        <span className="text-gray-400">—</span>
                      )}
                    </td>
                    <td className="px-4 py-2 border-b text-gray-700">{company.phone || '—'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <p className="mt-4 text-gray-600">
          Найдено компаний: {companies.length}
        </p>
      </div>
    </div>
  );
}